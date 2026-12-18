"""Create a synthetic DOCX with native line numbering and a full-width figure."""
import argparse
import sys
from docx.enum.style import WD_STYLE_TYPE
from math import sin, cos, pi
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor


# Word stores positions in twips. Elsevier elsarticle 3p uses 2 pc = 24 TeX pt.
GAP = round(24 * 1440 / 72.27)
FULL = Mm(210).twips - 2 * Mm(12).twips
COLUMN = (FULL - GAP) // 2
TABS = {"公式定位（通栏）": FULL, "公式定位（双栏内）": COLUMN}
SIZES = {"Title": 16, "Heading 1": 14, "Heading 2": 12, "Heading 3": 11,
         "Normal": 10.5, "图表定位": 10.5, "Caption": 9, "表内文字": 9,
         **{key: 10.5 for key in TABS}}


def build_figure(path):
    dpi = 1200
    canvas = Image.new("RGB", (round(186 / 25.4 * dpi), round(122 / 25.4 * dpi)), "white")
    draw = ImageDraw.Draw(canvas)
    bold = "timesbd.ttf"
    def font(point, face=bold):
        f = ImageFont.truetype(face, round(point * dpi / 72))
        if f.getname() != ("Times New Roman", "Bold"):
            raise ValueError("Install Times New Roman Bold before building the example")
        return f
    ink, gray, blue = "#182431", "#344453", "#236592"
    panels = [
        ("(a)  Vehicle speed", "Speed (km/h)", 100, lambda t: 46 + 25*sin(t*0.16)+13*sin(t*0.43)),
        ("(b)  Battery charge", "SOC (%)", 100, lambda t: 85-0.57*t+3*sin(t*0.25)),
        ("(c)  Generator output", "Power (kW)", 36, lambda t: 0 if t < 19 else 18+6*sin(t*0.28)+4*cos(t*0.59)),
        ("(d)  Fuel accumulation", "Fuel (g)", 160, lambda t: 0 if t < 19 else (t-19)*3.6),
    ]
    mm = lambda value: round(value * dpi / 25.4)
    for i, (title, ylabel, ymax, sample) in enumerate(panels):
        x, y = mm(96*(i % 2)), mm(63*(i // 2))
        draw.text((x+mm(2), y+mm(0.5)), title, font=font(10, bold), fill=ink)
        x0, x1 = x+mm(14), x+mm(87)
        y0, y1 = y+mm(12), y+mm(47)
        draw.text((x0, y+mm(6.5)), ylabel, font=font(10), fill=gray)
        stroke = round(dpi / 72)
        for step in range(5):
            u = step/4
            a, b = round(x0+(x1-x0)*u), round(y1-(y1-y0)*u)
            draw.line((x0, b, x0+mm(1), b), fill=ink, width=stroke)
            draw.text((x0-mm(1.6), b), str(round(ymax*u)), anchor="rm", font=font(9), fill=gray)
            draw.line((a, y1, a, y1-mm(1)), fill=ink, width=stroke)
            draw.text((a, y1+mm(2)), str(step*15), anchor="mt", font=font(9), fill=gray)
        draw.rectangle((x0,y0,x1,y1), outline=ink, width=stroke)
        draw.text(((x0+x1)//2, y1+mm(6.2)), "Time (s)", anchor="mt", font=font(10), fill=gray)
        points = []
        for n in range(241):
            t = n / 4
            points.append((x0+(x1-x0)*t/60, y1-(y1-y0)*sample(t)/ymax))
        draw.line(points, fill=blue, width=mm(1.3*25.4/72), joint="curve")
    canvas.save(path, dpi=(dpi, dpi))


def node(parent, name, attrs):
    item = OxmlElement("w:"+name)
    for key, value in attrs.items():
        item.set(qn("w:"+key), str(value))
    parent.append(item)
    return item


def layout(section, columns):
    pr = section._sectPr
    for old in pr.xpath("./w:lnNumType"):
        pr.remove(old)
    ln = node(pr, "lnNumType", {"countBy": 1, "start": 0, "distance": 36, "restart": "continuous"})
    cols = pr.xpath("./w:cols")[0]
    cols.addprevious(ln)
    cols.set(qn("w:num"), str(columns))
    cols.set(qn("w:space"), str(GAP))
    cols.set(qn("w:equalWidth"), "1")


def field(p, code, value):
    fld = node(p._p, "fldSimple", {"instr": code})
    node(node(fld,"r",{}),"t",{}).text = value


def add_reference(doc, kind, suffix):
    p = doc.add_paragraph("图 " if kind == "Figure" else "表 ")
    field(p, f" REF Proof{kind} ", "1")
    p.add_run(suffix)
    return p


def caption(doc, kind, text):
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.keep_with_next = kind == "Table"
    p.add_run("图 " if kind == "Figure" else "表 ")
    key = 1 if kind == "Figure" else 2
    node(p._p, "bookmarkStart", {"id": key, "name": "Proof"+kind})
    field(p, f" SEQ {kind} ", "1")
    node(p._p, "bookmarkEnd", {"id": key})
    p.add_run("  "+text)


def equation(doc, number, expression, style):
    p = doc.add_paragraph(style=style)
    p.add_run().add_tab()
    math = OxmlElement("m:oMath")
    run = OxmlElement("m:r")
    token = OxmlElement("m:t")
    token.text = expression
    run.append(token)
    math.append(run)
    p._p.append(math)
    p.add_run("\t(")
    key = number + 2
    node(p._p, "bookmarkStart", {"id": key, "name": f"ProofEq{number}"})
    field(p, " SEQ Equation ", str(number))
    node(p._p, "bookmarkEnd", {"id": key})
    p.add_run(")")


def eq_reference(doc, number, suffix):
    p = doc.add_paragraph("式（")
    field(p, f" REF ProofEq{number} ", str(number))
    p.add_run("）" + suffix)


def add_table(doc, heading_font):
    # Reuse the workbench's own three-line border implementation.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "academic-docx-editing/scripts"))
    from docx_workbench import edit_table
    from lxml import etree
    from docx.oxml import parse_xml
    rows = [
        ("样式", "中文字体", "英文与数字", "字号 (pt)", "使用位置"),
    ]
    labels = ["标题", "标题 1", "标题 2", "标题 3", "正文", "图表定位", "题注", "表内文字", *TABS]
    uses = ["论文题名", "一级节标题", "二级节标题", "三级节标题", "两种版式共用",
            "居中，无缩进", "图下、表上", "表头与数据", "单栏或跨栏", "左栏或右栏"]
    for (name, size), label, use in zip(SIZES.items(), labels, uses, strict=True):
        face = heading_font if name.startswith(("Title", "Heading")) else "宋体"
        rows.append((label, face, "Times New Roman", str(size), use))
    table = doc.add_table(rows=0, cols=5)
    table.alignment = WD_ALIGN_PARAGRAPH.CENTER
    table.autofit = False
    for col, width in zip(table.columns, [39, 29, 48, 26, 44]):
        col.width = Mm(width)
    for data in rows:
        row = table.add_row()
        for cell, value in zip(row.cells, data):
            p = cell.paragraphs[0]
            p.style = "表内文字"
            p.add_run(value)
    root = etree.fromstring(doc.element.xml.encode("utf-8"))
    edit_table(root, ("index", 1), 1, 12, 6)
    table._tbl.getparent().replace(table._tbl, parse_xml(etree.tostring(root.find(".//" + qn("w:tbl")))))


def build_docx(dest, figure, heading_font):
    doc = Document()
    doc.core_properties.title = "单栏与双栏排版样稿"
    doc.core_properties.author = "Synthetic layout sample"
    line = doc.styles.add_style("Line Number", WD_STYLE_TYPE.CHARACTER, builtin=True)
    line.element.find(qn("w:name")).set(qn("w:val"), "line number")
    body = doc.styles.add_style("表内文字", WD_STYLE_TYPE.PARAGRAPH)
    body.base_style = doc.styles["Normal"]
    body.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    body.paragraph_format.space_before = body.paragraph_format.space_after = Pt(5)
    quick = tuple(SIZES)
    for name in ("图表定位", *TABS):
        style = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        style.base_style = style.next_paragraph_style = doc.styles["Normal"]
        fmt = style.paragraph_format
        fmt.left_indent = fmt.right_indent = fmt.first_line_indent = Pt(0)
        fmt.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if name in TABS:
            fmt.alignment = WD_ALIGN_PARAGRAPH.LEFT
            fmt.tab_stops.add_tab_stop(Pt(TABS[name] / 40), WD_TAB_ALIGNMENT.CENTER)
            fmt.tab_stops.add_tab_stop(Pt(TABS[name] / 20), WD_TAB_ALIGNMENT.RIGHT)
    for style in doc.styles:
        style.quick_style = style.name in quick
        if style.quick_style:
            style.hidden = False
            style.unhide_when_used = False
            style.priority = quick.index(style.name) + 1
    for latent in doc.styles.latent_styles:
        latent.quick_style = latent.name in quick
    linked = {k+" Char": v for k, v in SIZES.items() if k.startswith(("Heading", "Title"))}
    for name, size in {**SIZES, **linked, "Footer": 9, "Footer Char": 9, "line number": 10.5}.items():
        if name not in doc.styles and name.endswith(" Char"):
            continue
        style = doc.styles[name]
        style.font.name, style.font.size = "Times New Roman", Pt(size)
        style.font.color.rgb = RGBColor(25, 29, 34)
        fonts = style._element.get_or_add_rPr().rFonts
        fonts.attrib.clear()
        heading = name.startswith(("Title", "Heading"))
        for slot in ("ascii", "hAnsi", "cs"):
            fonts.set(qn("w:"+slot), "Times New Roman")
        fonts.set(qn("w:eastAsia"), heading_font if heading else "宋体")
        style.font.bold = heading
        style.font.italic = False
        for size_cs in style.element.xpath("./w:rPr/w:szCs"):
            size_cs.set(qn("w:val"), str(int(size*2)))
    defaults = doc.styles.element.xpath("./w:docDefaults/w:rPrDefault/w:rPr/w:rFonts")[0]
    defaults.attrib.clear()
    defaults.attrib.update(doc.styles["Normal"].element.rPr.rFonts.attrib)
    title = doc.styles["Title"]
    title.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.space_after = Pt(6)
    for border in title.element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.getparent().remove(border)
    normal = doc.styles["Normal"].paragraph_format
    normal.line_spacing = 1.15
    normal.space_after = Pt(4)
    for level in (1, 2, 3):
        heads = doc.styles[f"Heading {level}"].paragraph_format
        heads.space_before, heads.space_after = Pt(10-level*2), Pt(4)
    cap = doc.styles["Caption"]
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before, cap.paragraph_format.space_after = Pt(3), Pt(7)
    section = doc.sections[0]
    section.page_width, section.page_height = Mm(210), Mm(297)
    section.left_margin = section.right_margin = Mm(12)
    section.top_margin = section.bottom_margin = Mm(12)
    section.header_distance = section.footer_distance = Mm(5)
    layout(section,1)
    footer=section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field(footer, " PAGE ", "1")
    title=doc.add_paragraph("单栏与双栏排版样稿", "Title")
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p=doc.add_paragraph("A4 纸，四边各留 12 mm。曲线为合成信号，仅用于比较图文尺寸。")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    layout(doc.add_section(WD_SECTION.CONTINUOUS),2)
    doc.add_heading("1 试验设置", level=1)
    doc.add_paragraph("图中展示了 60 s 内的车速、荷电状态、发电功率和累计燃油量。各面板使用相同的时间坐标，便于比较信号的变化。")
    doc.add_paragraph("每张子图有独立的量纲和刻度。合成数据只用于检查标签、线条和坐标轴的对齐效果。")
    doc.add_heading("2 组图布局", level=1)
    add_reference(doc, "Figure", " 的四个面板先在画布上组合，再以一张嵌入型图片放入通栏节。图题独立排版。")
    doc.add_paragraph("栏间距约 8.44 mm，每栏宽约 88.78 mm。换栏后，编号应接续左栏末行。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS),1)
    p=doc.add_paragraph(style="图表定位")
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_before = Pt(3)
    p.add_run().add_picture(str(figure), width=Mm(186))
    caption(doc, "Figure", "合成行驶信号：(a) 车速；(b) 电池荷电状态；(c) 发电功率；(d) 累计燃油量。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS),2)
    doc.add_heading("3 图后正文", level=1)
    add_reference(doc, "Figure", " 宽 186 mm，跨越两栏及栏间空白。四幅子图共用 0 至 60 s 的时间范围。")
    doc.add_paragraph("图题下方恢复双栏。核对图前、图后和下一页首行的行号，确认分节没有重置编号。")
    doc.add_heading("3.1 图宽与文字", level=2)
    doc.add_paragraph("通栏图的宽度与单栏稿的版心宽度相同。切换稿件版式时，只要保留原图宽度，图内文字的印刷尺寸就不会改变。")
    doc.add_paragraph("若改用栏内图，先在目标栏宽下比较刻度、轴标题与文字的大小，再决定是否拆分面板。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS), 1)
    doc.add_heading("3.2 图片与表格的定位", level=2)
    doc.add_paragraph("选中嵌入型图片所在的段落，应用“图表定位”样式。段落左右和首行缩进均为零，图片在当前栏内居中。对原生表格，使用表格属性中的居中选项，单元格文字另设样式。")
    layout(doc.add_section(WD_SECTION.NEW_PAGE), 1)
    doc.add_heading("4 公式与样式", level=1)
    doc.add_heading("4.1 单栏与通栏", level=2)
    eq_reference(doc, 1, "给出匀速运动的距离。速度 v 以 m/s 计，时间 t 以 s 计，距离 s 以 m 计。")
    equation(doc, 1, "s=vt", "公式定位（通栏）")
    layout(doc.add_section(WD_SECTION.CONTINUOUS), 2)
    doc.add_heading("4.2 双栏内定位", level=2)
    eq_reference(doc, 2, "表示恒定功率下的能量。功率 P 以 W 计，能量 E 以 J 计。")
    equation(doc, 2, "E=Pt", "公式定位（双栏内）")
    doc.add_heading("4.2.1 制表位", level=3)
    doc.add_paragraph("先按一次 Tab，再插入原生公式。退出公式后再按一次 Tab，输入带括号的编号。公式对准本栏中心，编号贴齐本栏右边。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS), 1)
    add_reference(doc, "Table", " 列出十种快捷样式。正文中文用宋体，英文与数字用 Times New Roman，标题字体可单独替换。")
    caption(doc, "Table", "单栏与双栏的快捷样式")
    add_table(doc, heading_font)
    doc.add_paragraph("注：表中字体指段落文字和编号。公式内部使用数学字体。原生表格需在表格属性中另设居中。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS), 2)
    doc.add_heading("5 图内字号", level=1)
    doc.add_paragraph("图中的轴标题和子图编号为 10 pt，刻度为 9 pt，均为粗体。改变正文样式不会改变图内字体。")
    doc.add_heading("6 放图检查", level=1)
    doc.add_paragraph("将整幅图缩小到一栏时，刻度字会缩至约 4.30 pt。此时应拆分子图或保留通栏，避免读者放大才能辨认。")
    layout(doc.add_section(WD_SECTION.CONTINUOUS), 1)
    doc.add_paragraph("同一张图放入不同栏宽时，以最终导出尺寸比较图中文字与五号正文。")
    doc.add_heading("6.1 复用定位样式", level=2)
    doc.add_paragraph("单栏或跨栏时，公式中心距左边界 93 mm，编号靠右对齐到 186 mm。双栏内从各自的栏左边界起算，两处制表位分别约为 44.39 mm 和 88.78 mm。")
    doc.add_paragraph("切换分栏后重新选择对应的公式定位样式。若改变页边距或栏间距，请重新设定制表位，并检查最长的公式是否挤到编号。")
    doc.save(dest)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("docx", type=Path)
    parser.add_argument("figure", type=Path)
    parser.add_argument("--heading-font", default="黑体", help="Installed Chinese title and section font")
    args=parser.parse_args()
    if args.docx.exists() or args.figure.exists() or args.docx.resolve() == args.figure.resolve():
        parser.error("Use two distinct new output paths")
    build_figure(args.figure)
    build_docx(args.docx, args.figure, args.heading_font)
