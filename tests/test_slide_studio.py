import importlib.util
from pathlib import Path
import tempfile
import unittest
from zipfile import ZipFile
from lxml import etree as ET

ROOT = Path(__file__).resolve().parents[1] / "skills/academic-slide-studio"
spec = importlib.util.spec_from_file_location("picker", ROOT/"scripts/picker.py")
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)


class Studio(unittest.TestCase):
    def test_code_and_notes_pairing(self):
        for bad in ("A", "DX", "123"):
            with self.assertRaises(ValueError):
                p.indices(bad, 2)
        parts = {"slide": (0, [b"a", b"b", b"c"]), "notes": (0, [b"A", b"B", b"C"]),
                 "last": (1, [b"1", b"2", b"3"]), "media": (-1, [b"image"])}
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/"mix.pptx"
            p.write_deck(path, parts, p.indices("CB", 2))
            with ZipFile(path) as z:
                self.assertEqual([z.read(f) for f in parts], [b"c", b"C", b"2", b"image"])
            with self.assertRaises(FileExistsError):
                p.write_deck(path, parts, [0, 0])

    def test_roles(self):
        shape = ET.fromstring(f'<p:sp xmlns:p="{p.NS["p"]}" xmlns:a="{p.NS["a"]}">'
            '<p:nvSpPr><p:cNvSpPr txBox="1"/></p:nvSpPr><p:spPr><a:prstGeom prst="rect"/>'
            '</p:spPr></p:sp>')
        for name in ("Title", "Subtitle", "章节导航 背景", "Panel heading", "引导栏"):
            p.outline(shape, name)
            self.assertTrue(p.xp(shape, ".//a:ln/a:noFill"))
        p.outline(shape, "结论")
        self.assertTrue(p.xp(shape, ".//a:ln/a:solidFill"))
        self.assertFalse(p.xp(shape, ".//@txBox"))

    def test_table(self):
        frame = ET.fromstring(f'<p:graphicFrame xmlns:p="{p.NS["p"]}" xmlns:a="{p.NS["a"]}">'
            '<p:xfrm><a:ext/></p:xfrm><a:tbl><a:tblGrid><a:gridCol w="952500"/></a:tblGrid>'
            + '<a:tr h="952500"><a:tc/></a:tr>'*3 + '</a:tbl></p:graphicFrame>')
        p.compact(frame, frame.find(p.A+"tbl"), {})
        self.assertEqual([int(x)//p.PX for x in p.xp(frame, ".//a:tr/@h")], [46,43,43])
        self.assertEqual(p.xp(frame, ".//a:solidFill/../@w"), ["19050","9525","19050"])
        self.assertFalse(p.xp(frame, ".//a:lnL/a:solidFill|.//a:lnR/a:solidFill"))
