"""Regression checks for the shipped proof, not universal journal requirements."""
from pathlib import Path
from struct import unpack
import unittest
from zipfile import ZipFile

from lxml import etree as ET

PROOF = (Path(__file__).resolve().parents[1] / "skills/academic-manuscript-layout"
         / "assets/wps-double-column-proof")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class LayoutProof(unittest.TestCase):
    def test_styles_and_font_slots(self):
        with ZipFile(PROOF.with_suffix(".docx")) as z:
            styles = ET.fromstring(z.read("word/styles.xml"))
        by_id = {s.get(W+"styleId"): s for s in styles.findall(W+"style")}
        quick = {k for k, s in by_id.items() if s.find(W+"qFormat") is not None}
        self.assertEqual(quick, {"Normal", "Title", "Heading1", "Heading2", "Heading3",
                                 "Caption", "表内文字", "图表定位", "公式定位（通栏）", "公式定位（双栏内）"})
        for key, size in {"Title": 32, "Heading1": 28, "Heading2": 24, "Heading3": 22,
                          "Normal": 21, "Caption": 18, "表内文字": 18}.items():
            self.assertEqual(by_id[key].find(W+"rPr/"+W+"sz").get(W+"val"), str(size))
        picture = by_id["图表定位"].find(W+"pPr")
        self.assertEqual(picture.find(W+"jc").get(W+"val"), "center")
        for attr in ("left", "right", "firstLine"):
            self.assertEqual(picture.find(W+"ind").get(W+attr), "0")
        for key, width in [("公式定位（通栏）", 10546), ("公式定位（双栏内）", 5034)]:
            tabs = by_id[key].findall(".//"+W+"tab")
            self.assertEqual([(t.get(W+"val"), int(t.get(W+"pos"))) for t in tabs],
                             [("center", width//2), ("right", width)])
        for key in quick | {"LineNumber", "Footer"}:
            f = by_id[key].find(W+"rPr/"+W+"rFonts")
            self.assertFalse(any("theme" in a.lower() for a in f.attrib), key)
            self.assertEqual(f.get(W+"eastAsia"), "黑体" if key in {"Title", "Heading1", "Heading2", "Heading3"} else "宋体")
            for slot in ("ascii", "hAnsi"):
                self.assertEqual(f.get(W+slot), "Times New Roman")
        for e in styles.iter(W+"lsdException"):
            if e.get(W+"qFormat") == "1":
                self.assertIn(e.get(W+"name").lower(), {"normal", "title", "heading 1", "heading 2", "heading 3", "caption"})

    def test_layout_and_native_objects(self):
        with ZipFile(PROOF.with_suffix(".docx")) as z:
            doc = ET.fromstring(z.read("word/document.xml"))
            png = z.read("word/media/image1.png")
        self.assertEqual(unpack(">IIBB", png[16:26]), (8787, 5764, 8, 2))
        start = png.index(b"pHYs") + 4
        self.assertEqual(unpack(">IIB", png[start:start+9]), (47244, 47244, 1))
        self.assertEqual(int(doc.find(".//{*}inline/{*}extent").get("cx")), 186*36000)
        sections = list(doc.iter(W+"sectPr"))
        self.assertEqual([s.find(W+"cols").get(W+"num") for s in sections],
                         list("1212112121"))
        for s in sections:
            self.assertEqual(s.find(W+"lnNumType").get(W+"restart"), "continuous")
            self.assertEqual(s.find(W+"cols").get(W+"space"), "478")
            for side in ("top", "bottom", "left", "right"):
                self.assertEqual(s.find(W+"pgMar").get(W+side), "680")
        fields = [e.get(W+"instr").strip() for e in doc.iter(W+"fldSimple")]
        bookmarks = {b.get(W+"name") for b in doc.iter(W+"bookmarkStart")}
        for kind in ("Figure", "Table"):
            self.assertIn("SEQ "+kind, fields)
            self.assertIn("REF Proof"+kind, fields)
            self.assertIn("Proof"+kind, bookmarks)
        eqs = [p for p in doc.iter(W+"p") if p.find("{*}oMath") is not None]
        self.assertEqual(len(eqs), 2)
        for i, (p, name) in enumerate(zip(eqs, ("公式定位（通栏）", "公式定位（双栏内）")), 1):
            self.assertEqual(p.find(".//"+W+"pStyle").get(W+"val"), name)
            self.assertEqual(len(list(p.iter(W+"tab"))), 2)
            self.assertIn(f"ProofEq{i}", bookmarks)
            self.assertIn(f"REF ProofEq{i}", fields)
        self.assertEqual(fields.count("SEQ Equation"), 2)
        self.assertEqual(len(list(doc.iter(W+"tr"))), 11)
        self.assertEqual(len([p for p in doc.iter(W+"pStyle") if p.get(W+"val") == "表内文字"]), 55)

    def test_wps_pdf(self):
        try:
            import pdfplumber
            from pypdf import PdfReader
        except ImportError:
            self.skipTest("Install pdfplumber and pypdf to check the exported proof")
        path = PROOF.with_suffix(".pdf")
        for page in PdfReader(path).pages:
            for ref in page["/Resources"]["/Font"].get_object().values():
                font = ref.get_object()
                desc = font.get("/DescendantFonts", [ref])[0].get_object()["/FontDescriptor"]
                self.assertTrue(any(k in desc for k in ("/FontFile", "/FontFile2", "/FontFile3")))
        with pdfplumber.open(path) as pdf:
            self.assertEqual(len(pdf.pages), 2)
            self.assertAlmostEqual(pdf.pages[0].images[0]["width"]*25.4/72, 186, delta=0.1)
            page2 = pdf.pages[1]
            for width in (186, 88.78):
                end = (12 + width)*72/25.4
                center = (12 + width/2)*72/25.4
                glyphs = [c for c in page2.chars if "Math" in c["fontname"]
                          and abs(c["x0"]-center) < 25]
                self.assertTrue(glyphs)
                self.assertAlmostEqual((glyphs[0]["x0"]+glyphs[-1]["x1"])/2, center, delta=0.5)
                self.assertTrue(any(c["text"] == ")" and abs(c["x1"]-end)<0.5 for c in page2.chars))
            for page, expected, right in zip(pdf.pages, [range(1, 30), range(30, 57)],
                                             [[*range(9, 14), *range(21, 27)],
                                              [*range(38, 42), *range(48, 51)]]):
                # Number baselines are at fixed horizontal offsets in this WPS fixture.
                words = [w for w in page.extract_words(x_tolerance=1, extra_attrs=["size", "fontname"]) if w["text"].isdigit()]
                lhs = [int(w["text"]) for w in words if abs(w["x1"]-32.2) < 1]
                rhs = [int(w["text"]) for w in words if abs(w["x1"]-307.77) < 1]
                self.assertEqual(rhs, list(right))
                self.assertEqual(lhs, [n for n in expected if n not in rhs])
                for ch in page.chars:
                    text = ch["text"]
                    face = ch["fontname"].split("+")[-1]
                    if text.isascii() and text.isalnum():
                        self.assertTrue(face.startswith("TimesNewRoman"), (text, face))
                    if "\u4e00" <= text <= "\u9fff":
                        self.assertEqual(face, "SimHei" if ch["size"] > 10.8 else "SimSun", text)
