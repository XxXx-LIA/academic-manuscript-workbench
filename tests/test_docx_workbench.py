import hashlib
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
SCRIPT = ROOT / "skills" / "academic-docx-editing" / "scripts" / "docx_workbench.py"
sys.path.insert(0, str(SCRIPT.parent))
import docx_workbench as tool


def fixture(path, duplicate=False):
    """A self-contained OOXML fixture reproduced without a Word dependency."""
    template = f'''<w:document xmlns:w="{tool.W}" xmlns:m="{tool.M}">
    <w:body>
    <w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>Word 公式与三线表样稿</w:t></w:r></w:p>
    <w:p><w:r><w:t>式（3）给出模型。Word REF 引用：</w:t></w:r><w:fldSimple w:instr=" REF Eq3 \\h "><w:r><w:t>3</w:t></w:r></w:fldSimple></w:p>
    <w:p><w:r><w:t>页码引用：</w:t></w:r><w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> PAGE</w:instrText></w:r><w:r><w:instrText xml:space="preserve">REF Eq3 \\h </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
    <w:p><m:oMath><m:r><m:t>y</m:t></m:r><m:r><m:t>=</m:t></m:r><m:sSup><m:e><m:r><m:t>x</m:t></m:r></m:e><m:sup><m:r><m:t>2</m:t></m:r></m:sup></m:sSup></m:oMath><w:r><w:t>（2）</w:t></w:r></w:p>
    <w:p><m:oMath><m:r><m:t>E</m:t></m:r><m:r><m:t>=</m:t></m:r><m:f><m:num><m:r><m:t>q</m:t></m:r></m:num><m:den><m:r><m:t>m</m:t></m:r></m:den></m:f></m:oMath><w:r><w:t>（</w:t></w:r><w:bookmarkStart w:id="3" w:name="Eq3"/><w:fldSimple w:instr=" SEQ Equation \\r 3 "><w:r><w:t>3</w:t></w:r></w:fldSimple><w:bookmarkEnd w:id="3"/><w:r><w:t>）</w:t></w:r></w:p>
    <w:p><w:r><w:t>表 1　循环结果</w:t></w:r></w:p>
    <w:tbl><w:tblPr><w:tblW w:w="6000" w:type="dxa"/><w:tblBorders><w:insideV w:val="single" w:sz="16"/></w:tblBorders></w:tblPr><w:tblGrid><w:gridCol w:w="3000"/><w:gridCol w:w="3000"/></w:tblGrid>
    {make_row("试验工况", "THC (g/km)")}{make_row("40 ℃关闭", "0.040")}{make_row("40 ℃制冷", "0.020")}
    </w:tbl>
    <w:p><w:r><w:t>注：本表为合成测试数据。</w:t></w:r></w:p>
    <w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1440" w:bottom="1440" w:left="1440" w:right="1440"/></w:sectPr>
    </w:body></w:document>'''
    root = tool.parse(template.encode())
    if duplicate:
        label = tool.xp(root, ".//m:oMath")[0].getparent()
        tool.xp(label, ".//w:t")[0].text = "（3）"
    content_types = '''<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
      <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
      <Default Extension="xml" ContentType="application/xml"/>
      <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
      <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
    </Types>'''
    relationships = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
      <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
    </Relationships>'''
    styles_rels = '''<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
      <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
    </Relationships>'''
    styles = f'''<w:styles xmlns:w="{tool.W}"><w:docDefaults><w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Microsoft YaHei"/><w:sz w:val="24"/></w:rPr></w:rPrDefault></w:docDefaults>
    <w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:spacing w:after="180"/></w:pPr></w:style>
    <w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:rPr><w:b/><w:sz w:val="36"/></w:rPr></w:style></w:styles>'''
    with ZipFile(path, "x") as doc:
        doc.writestr("[Content_Types].xml", content_types)
        doc.writestr("_rels/.rels", relationships)
        doc.writestr("word/_rels/document.xml.rels", styles_rels)
        doc.writestr("word/styles.xml", styles)
        doc.writestr(tool.MAIN, tool.serialize(root))


def make_row(left, right):
    def cell(text):
        return (f'<w:tc><w:tcPr><w:tcW w:w="3000" w:type="dxa"/><w:tcBorders>'
                f'<w:right w:val="single" w:sz="16"/></w:tcBorders></w:tcPr>'
                f'<w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:tc>')
    return f"<w:tr>{cell(left)}{cell(right)}</w:tr>"


def cli(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)], capture_output=True, text=True)


def root_for(path):
    with ZipFile(path) as doc:
        return tool.parse(doc.read(tool.MAIN))


class WorkbenchTest(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)
        self.source = self.folder / "original.docx"
        self.output = self.folder / "revision.docx"
        fixture(self.source)
        self.digest = hashlib.sha256(self.source.read_bytes()).digest()

    def call(self, *args):
        result = cli(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def same_other_package_parts(self, source, target):
        with ZipFile(source) as a, ZipFile(target) as b:
            self.assertEqual(a.namelist(), b.namelist())
            for name in a.namelist():
                if name != tool.MAIN:
                    self.assertEqual(a.read(name), b.read(name), name)

    def test_replace_denominator_preserves_number_bookmark_reference_and_other_formula(self):
        before = self.call("inspect", self.source)
        self.assertEqual([item["number"] for item in before["equations"]], ["2", "3"])
        self.assertEqual([ref["status"] for ref in before["reference_fields"]], ["ok", "ok"])
        self.assertEqual([ref["field"] for ref in before["reference_fields"]], ["REF", "PAGEREF"])
        self.call("replace-equation", self.source, self.output, "--number", "（3）",
                  "--part", "denominator", "--omml-file", FIXTURES / "denominator.xml")
        after = self.call("inspect", self.output)
        self.assertEqual(before["reference_fields"], after["reference_fields"])
        self.assertEqual(after["equations"][1]["bookmarks"], ["Eq3"])
        a, b = root_for(self.source), root_for(self.output)
        denominator = tool.xp(b, ".//m:den")[0]
        self.assertEqual(tool.xp(denominator, ".//m:t/text()"), ["2", "m", "0"])
        self.assertEqual(len(tool.xp(denominator, "./m:sSub")), 1)
        # Reverting the selected subtree must yield the original main document tree.
        denominator.getparent().replace(denominator, tool.xp(a, ".//m:den")[0])
        self.assertEqual(etree.tostring(root_for(self.source)), etree.tostring(b))
        self.same_other_package_parts(self.source, self.output)
        self.assertEqual(self.digest, hashlib.sha256(self.source.read_bytes()).digest())

    def test_three_line_table_preserves_text_and_formula(self):
        self.call("three-line-table", self.source, self.output, "--caption", "1")
        a, b = root_for(self.source), root_for(self.output)
        self.assertEqual(tool.xp(a, ".//w:t/text()"), tool.xp(b, ".//w:t/text()"))
        self.assertEqual([etree.tostring(e) for e in tool.xp(a, ".//m:oMath")],
                         [etree.tostring(e) for e in tool.xp(b, ".//m:oMath")])
        table = tool.xp(b, ".//w:tbl")[0]
        self.assertEqual(tool.xp(table, "./w:tblPr/w:tblBorders/w:insideV/@w:val"), ["nil"])
        self.assertEqual(tool.xp(table, "./w:tr[1]/w:tc/w:tcPr/w:tcBorders/w:bottom/@w:sz"), ["6", "6"])
        self.assertEqual(tool.xp(table, "./w:tr[2]/w:tc/w:tcPr/w:tcBorders/w:bottom/@w:val"), ["nil", "nil"])
        self.assertEqual(tool.xp(table, "./w:tr[3]/w:tc/w:tcPr/w:tcBorders/w:bottom/@w:sz"), ["12", "12"])
        self.assertEqual(tool.xp(table, "./w:tr[1]/w:trPr/w:tblHeader/@w:val"), ["1"])
        self.same_other_package_parts(self.source, self.output)

    def test_duplicate_number_and_existing_destination_refuse(self):
        dup = self.folder / "duplicate.docx"
        fixture(dup, True)
        args = ("--number", "3", "--omml-file", FIXTURES / "denominator.xml")
        result = cli("replace-equation", dup, self.output, *args)
        self.assertIn("found 2", result.stderr)
        self.assertFalse(self.output.exists())
        result = cli("replace-equation", self.source, self.source, *args)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(self.digest, hashlib.sha256(self.source.read_bytes()).digest())

    def test_existing_dangling_bookmark_is_reported(self):
        root = root_for(self.source)
        field = tool.xp(root, ".//w:fldSimple")[0]
        field.set(tool.tag("w", "instr"), " REF MISSING ")
        report = tool.inspect_roots({tool.MAIN: root})
        self.assertEqual(report["reference_fields"][0]["status"], "missing")
        self.assertEqual(report["reference_fields"][1]["status"], "ok")

    def test_whole_replacement_in_layout_table_has_chapter_number(self):
        root = root_for(self.source)
        body = tool.xp(root, "./w:body")[0]
        table = tool.parse(f'<w:tbl xmlns:w="{tool.W}" xmlns:m="{tool.M}"><w:tr>'
                           '<w:tc><w:p><m:oMath><m:r><m:t>x</m:t></m:r></m:oMath></w:p></w:tc>'
                           '<w:tc><w:p><w:r><w:t>（3-1）</w:t></w:r></w:p></w:tc>'
                           '</w:tr></w:tbl>'.encode())
        body.insert(len(body) - 1, table)
        original = self.folder / "layout.docx"
        with ZipFile(self.source) as archive:
            tool.save_copy(archive, root, original)
        self.call("replace-equation", original, self.output, "--number", "3-1",
                  "--omml-file", FIXTURES / "denominator.xml")
        edited = root_for(self.output)
        math = tool.xp(edited, ".//w:tbl//m:oMath")[0]
        self.assertEqual(tool.xp(math, ".//m:t/text()"), ["2", "m", "0"])
        self.assertEqual(tool.xp(edited, ".//w:tbl/w:tr/w:tc/w:p/w:r/w:t/text()")[-1], "（3-1）")

    def test_stale_numeric_ref_cache_is_reported(self):
        root = root_for(self.source)
        field = tool.xp(root, ".//w:fldSimple")[0]
        tool.xp(field, ".//w:t")[0].text = "4"
        report = tool.inspect_roots({tool.MAIN: root})
        self.assertEqual(report["reference_fields"][0]["status"], "ok")
        self.assertEqual(report["equations"][1]["suspicious_ref_caches"][0]["cached_text"], "4")


if __name__ == "__main__":
    unittest.main()
