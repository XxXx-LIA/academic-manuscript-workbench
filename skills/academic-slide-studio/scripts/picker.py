"""Build a self-contained native PPTX layout picker from a trusted master and layout plan."""
import argparse
import base64
import hashlib
import json
import posixpath
from pathlib import Path
import subprocess
import zlib
from zipfile import ZipFile, ZIP_DEFLATED
from lxml import etree as ET

ROOT = Path(__file__).resolve().parents[1]
NS = dict(p="http://schemas.openxmlformats.org/presentationml/2006/main",
          a="http://schemas.openxmlformats.org/drawingml/2006/main",
          r="http://schemas.openxmlformats.org/officeDocument/2006/relationships")
A = "{%s}" % NS["a"]
PX = 9525
SCENES = ("proposal", "midterm", "final", "conference")


def check(ok, message):
    if not ok:
        raise ValueError(message)


def xp(el, path):
    return el.xpath(path, namespaces=NS)


def xml(data):
    return ET.fromstring(data, parser=ET.XMLParser(resolve_entities=False, no_network=True))


def related(parts, path, kind):
    d, name = posixpath.split(path)
    rels = xml(parts[f"{d}/_rels/{name}.rels"])
    return {r.get("Id"): posixpath.normpath(posixpath.join(d, r.get("Target"))).lstrip("/")
            for r in rels if r.get("Type", "").endswith("/" + kind) and not r.get("TargetMode")}


def pages(parts):
    path = "ppt/presentation.xml"
    rel = related(parts, path, "slide")
    result = []
    for rid in xp(xml(parts[path]), "./p:sldIdLst/p:sldId/@r:id"):
        slide = rel[rid]
        notes, = related(parts, slide, "notesSlide").values()
        result.append((slide, notes))
    check(result and len(set(sum(result, ()))) == 2*len(result), "Missing or shared slide/notes")
    return result


def outline(sp, name):
    title = name in {"Title", "Subtitle", "Panel heading", "会议报告", "原题", "标题", "副标题"}
    heading = title or name.startswith(("章节导航", "引导栏", "导航栏", "Nav:")) or xp(
        sp, './p:nvSpPr/p:nvPr/p:ph[@type="title" or @type="ctrTitle" or @type="subTitle"]')
    prop = sp.find("p:spPr", NS)
    line = prop.find(A+"ln")
    if line is None:
        line = ET.Element(A+"ln")
        pos = next((i for i, child in enumerate(prop)
                    if ET.QName(child).localname in ("effectLst", "effectDag", "scene3d", "sp3d", "extLst")), len(prop))
        prop.insert(pos, line)
    if heading:
        line.clear()
        ET.SubElement(line, A+"noFill")
        return
    sp.find("p:nvSpPr/p:cNvSpPr", NS).attrib.pop("txBox", None)
    check(xp(sp, './p:spPr/a:prstGeom[@prst="rect" or @prst="roundRect"]|./p:nvSpPr/p:nvPr/p:ph'),
          f"Use native rectangles for body: {name}")
    if not xp(line, './a:solidFill') or int(line.get("w", 0)) < PX:
        line.clear()
        line.set("w", str(PX))
        ET.SubElement(ET.SubElement(line, A+"solidFill"), A+"srgbClr", val="6688B9")


def compact(frame, table, layout):
    rows = xp(table, "./a:tr")
    grid = xp(table, "./a:tblGrid/a:gridCol")
    check(len(rows) >= 2 and not xp(table, ".//a:tc[@rowSpan or @gridSpan or @hMerge or @vMerge]"),
          "Use a single header and unmerged table")
    props = table.find(A+"tblPr")
    if props is None:
        props = ET.Element(A+"tblPr")
        table.insert(0, props)
    props.clear()
    ET.SubElement(props, A+"tableStyleId").text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    size = frame.find("p:xfrm/a:ext", NS)
    widths = layout.get("cols", [int(c.get("w"))/PX for c in grid])
    check(len(widths) == len(grid) and min(widths) > 0, "Column widths")
    for c, w in zip(grid, widths):
        c.set("w", str(round(w*PX)))
    size.set("cx", str(sum(round(w*PX) for w in widths)))
    heights = layout.get("rows", [min(int(row.get("h"))/PX, 46 if i == 0 else 43)
                                  for i, row in enumerate(rows)])
    check(len(heights) == len(rows) and min(heights) > 0, "Row heights")
    size.set("cy", str(sum(round(h*PX) for h in heights)))
    for i, row in enumerate(rows):
        row.set("h", str(round(heights[i]*PX)))
        for cell in xp(row, "./a:tc"):
            cp = cell.find(A+"tcPr")
            if cp is None:
                cp = ET.SubElement(cell, A+"tcPr")
            cp.clear()
            cp.attrib.update(dict(anchor="ctr", marL="47625", marR="47625", marT="19050", marB="19050"))
            for side, w in dict(L=0, R=0, T=19050 if i == 0 else 0,
                                B=9525 if i == 0 else 19050 if i == len(rows)-1 else 0).items():
                ln = ET.SubElement(cp, A+"ln"+side, w=str(w))
                if w:
                    ET.SubElement(ET.SubElement(ln, A+"solidFill"), A+"srgbClr", val="000000")
                else:
                    ET.SubElement(ln, A+"noFill")
            ET.SubElement(cp, A+"noFill")


def objects(slide):
    for obj in xp(slide, "./p:cSld/p:spTree/*[self::p:sp or self::p:pic or self::p:graphicFrame]"):
        nv = xp(obj, "./*/p:cNvPr")[0]
        yield nv.get("id"), nv.get("name"), obj


def variant(data, notes, spec, size):
    s, n = xml(data), xml(notes)
    check(not xp(s, ".//p:grpSp"), "Ungroup before layout planning")
    edits = spec.get("objects", {}).copy()
    for oid, name, obj in objects(s):
        edit = edits.pop(oid, {})
        if xp(obj, "./p:txBody//a:t"):
            outline(obj, name)
        if "box" in edit:
            x, y, w, h = [round(o*PX) for o in edit["box"]]
            check(w > 0 and h > 0 and min(x, y) >= 0 and x+w <= size[0]+1 and y+h <= size[1]+1, oid)
            xf, = xp(obj, "./p:spPr/a:xfrm|./p:xfrm")
            xf.find(A+"off").attrib.update(dict(x=str(x), y=str(y)))
            xf.find(A+"ext").attrib.update(dict(cx=str(w), cy=str(h)))
        if "align" in edit:
            check(edit["align"] in ("l", "ctr", "r"), "Alignment")
            for para in xp(obj, "./p:txBody/a:p"):
                prop = para.find(A+"pPr")
                if prop is None:
                    prop = ET.Element(A+"pPr")
                    para.insert(0, prop)
                prop.set("algn", edit["align"])
        for t in xp(obj, "./p:txBody//a:t"):
            if edit.get("omitOrdinal") and t.text and t.text.startswith(("1、", "2、")):
                t.text = t.text[2:]
        for table in xp(obj, ".//a:tbl"):
            compact(obj, table, edit)
    check(not edits, f"Unknown shape IDs: {edits}")
    paras = xp(n, './/p:sp[p:nvSpPr/p:nvPr/p:ph[@type="body"]]/p:txBody/a:p')
    for old, new in spec.get("directions", {}).items():
        hits = [t for p in paras for t in xp(p, ".//a:t") if old in (t.text or "")]
        check(hits, f"Missing cue {old}")
        for t in hits:
            t.text = t.text.replace(old, new)
    cues = ["".join(xp(p, ".//a:t/text()")).strip() for p in paras]
    check(cues and cues[0] == "Notes" and "Sources" in cues and any(cues[cues.index("Sources")+1:]),
          "Require speaker Notes and Sources")
    cues = [v for v in cues[1:cues.index("Sources")] if v]
    check(cues, "No speaker cues")
    return ET.tostring(s, encoding="UTF-8"), ET.tostring(n, encoding="UTF-8"), cues


def indices(code, count):
    check(len(code) == count and set(code) <= set("ABC"), "One A/B/C per slide")
    return ["ABC".index(c) for c in code]


def write_deck(path, parts, choices):
    with ZipFile(path, "x", ZIP_DEFLATED) as z:
        for name, (page, payloads) in parts.items():
            z.writestr(name, payloads[choices[page] if page >= 0 else 0])


def b64(data):
    return base64.b64encode(data).decode("ascii")


def encode(data):
    return [b64(zlib.compress(data, 7)[2:-4]), len(data), zlib.crc32(data)]


def build(source, plan, out, code=None, render=False):
    with ZipFile(source) as z:
        check(len(z.infolist()) < 65535 and sum(f.file_size for f in z.infolist()) < 512*1024**2,
              "Use smaller PPTX")
        data = {f:z.read(f) for f in z.namelist()}
    order = pages(data)
    size = xml(data["ppt/presentation.xml"]).find("p:sldSz", NS)
    dims = tuple(int(size.get(k)) for k in ("cx", "cy"))
    if plan is None:
        for i, (slide, _) in enumerate(order, 1):
            print(i, [(oid, name, ET.QName(obj).localname) for oid, name, obj in objects(xml(data[slide]))])
        return
    count = len(order)
    check(count == len(plan["pages"]) and set(plan["presets"]) == set(SCENES), "Plan mismatch")
    presets = {k:indices(plan["presets"][k], count) for k in SCENES}
    meta = dict(title=plan["title"], titles=[p["title"] for p in plan["pages"]],
                scene=plan["scene"], presets=presets)
    chosen = indices(code, count) if code is not None else presets[meta["scene"]]
    parts = {k:(-1,[v]) for k,v in data.items()}
    layouts = []
    for i, (slide, notes) in enumerate(order):
        row, slides, cues = [], [], []
        for spec in plan["pages"][i]["layouts"]:
            page, note, lines = variant(data[slide], data[notes], spec, dims)
            slides.append(page)
            cues.append(note)
            row.append(dict(title=spec["title"], notes=lines))
        check(len(row) == 3 and len(set(slides)) == 3, f"Need three layouts on page {i+1}")
        parts[slide], parts[notes] = (i, slides), (i, cues)
        layouts.append(row)

    out.mkdir(parents=True, exist_ok=False)
    write_deck(out/"selected.pptx", parts, chosen)
    if not render:
        return
    for j, letter in enumerate("ABC"):
        path = out/(letter+".pptx")
        write_deck(path, parts, [j]*count)
        subprocess.run(["powershell.exe", "-NoProfile", "-File", str(ROOT/"scripts"/"render.ps1"),
                        "-Pptx", str(path.resolve())], check=True)
        for i, row in enumerate(layouts):
            row[j]["image"] = b64((out/f"{letter}-{i+1}.png").read_bytes())
    packed = {f:[i, list(map(encode, values))] for f,(i, values) in parts.items()}
    digest = hashlib.sha256(source.read_bytes()+json.dumps(plan,sort_keys=True).encode()).hexdigest()
    payload = json.dumps([layouts, packed, meta, "academic-slide-"+digest], ensure_ascii=False)
    template = (ROOT/"assets"/"picker.html").read_text("utf8")
    (out/"picker.html").write_text(template.replace("__PAYLOAD__", payload.replace("<", r"\u003c")), "utf8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--code")
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    if not args.plan and (args.out or args.render or args.code) or args.plan and not args.out:
        parser.error("Supply both --plan and --out for export")
    build(args.source, json.loads(args.plan.read_text("utf-8-sig")) if args.plan else None,
          args.out, args.code, args.render)
