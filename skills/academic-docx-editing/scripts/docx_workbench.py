#!/usr/bin/env python3
"""Inspect DOCX and make scoped Office Math or three-line table edits."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import sys
import unicodedata
from zipfile import ZipFile

from lxml import etree


W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MATHML = "http://www.w3.org/1998/Math/MathML"
NS = {"w": W, "m": M}
MAIN = "word/document.xml"
NUMBER = r"\d+(?:\s*[.\-–]\s*\d+)*[a-zA-Z]?"
LABEL = re.compile(r"(?:式\s*)?\(\s*(" + NUMBER + r")\s*\)")
PLAIN_LABEL = re.compile(r"式\s*(" + NUMBER + r")")
MENTION = re.compile(r"(?:公式|式)\s*\(\s*(" + NUMBER + r")\s*\)", re.I)
FIELD = re.compile(r'^\s*(REF|PAGEREF|SEQ)\s+(?:"([^"]+)"|([^\s\\]+))', re.I)
STORY = re.compile(r"word/(?:document|header\d+|footer\d+|footnotes|endnotes|comments\d*)\.xml$")
REVISION = "ancestor::w:ins | ancestor::w:del | ancestor::w:moveFrom | ancestor::w:moveTo"
ORDER = {
    "tblPr": "tblStyle tblpPr tblOverlap bidiVisual tblStyleRowBandSize tblStyleColBandSize tblW jc tblCellSpacing tblInd tblBorders shd tblLayout tblCellMar tblLook tblCaption tblDescription tblPrChange",
    "tcPr": "cnfStyle tcW gridSpan hMerge vMerge tcBorders shd noWrap tcMar textDirection tcFitText vAlign hideMark headers cellIns cellDel cellMerge tcPrChange",
    "trPr": "cnfStyle divId gridBefore gridAfter wBefore wAfter cantSplit trHeight tblHeader tblCellSpacing jc hidden ins del trPrChange",
}


def tag(prefix, name):
    return f"{{{NS[prefix]}}}{name}"


def xp(node, expression):
    return node.xpath(expression, namespaces=NS)


def parse(data):
    root = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False))
    if root.getroottree().docinfo.doctype:
        raise ValueError("DOCTYPE is outside the supported XML format.")
    return root


def serialize(root):
    return etree.tostring(root.getroottree(), encoding="UTF-8", xml_declaration=True, standalone=True)


def normalized(text):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text)).replace("–", "-").casefold()


def visible(node):
    return "".join(t.text or "" for t in xp(node, ".//w:t[not(ancestor::w:del or ancestor::w:moveFrom)]"))


def label_number(text, has_seq=False):
    text = unicodedata.normalize("NFKC", text).strip()
    match = LABEL.fullmatch(text) or PLAIN_LABEL.fullmatch(text)
    if not match and has_seq:
        match = re.fullmatch(r"(" + NUMBER + r")", text)
    return normalized(match[1]) if match else None


def field_code(code):
    match = FIELD.match(code or "")
    return (match[1].upper(), match[2] or match[3]) if match else None


def fields(root):
    """Collect simple and complex fields, including fields split across runs."""
    active = []
    for node in root.iter():
        if node.tag == tag("w", "fldSimple"):
            yield node, field_code(node.get(tag("w", "instr"))), visible(node)
        elif node.tag == tag("w", "fldChar"):
            kind = node.get(tag("w", "fldCharType"))
            if kind == "begin":
                active.append({"anchor": node, "code": [], "text": [], "result": False})
            elif kind == "separate" and active:
                active[-1]["result"] = True
            elif kind == "end" and active:
                data = active.pop()
                yield data["anchor"], field_code("".join(data["code"])), "".join(data["text"])
        elif active and node.tag == tag("w", "instrText") and not active[-1]["result"]:
            active[-1]["code"].append(node.text or "")
        elif node.tag == tag("w", "t") and active:
            for data in active:
                if data["result"]:
                    data["text"].append(node.text or "")


def context_for_equation(math, seq_paragraphs):
    paras = xp(math, "ancestor::w:p[1]")
    if not paras:
        return None, []
    p = paras[0]
    block = math.getparent() if math.getparent().tag == tag("m", "oMathPara") else math
    flat = list(p.iter())
    indices = {n: i for i, n in enumerate(flat)}
    tail_start = indices[block] + sum(1 for _ in block.iter())
    suffix = "".join(n.text or "" for n in flat[tail_start:] if n.tag == tag("w", "t"))
    before = "".join(n.text or "" for n in flat[:indices[block]] if n.tag == tag("w", "t"))
    number = label_number(suffix, p in seq_paragraphs)
    if not before.strip() and number:
        return number, [p]
    # A common thesis layout stores the equation and its label in separate cells.
    rows = xp(p, "ancestor::w:tr[1]")
    cells = xp(p, "ancestor::w:tc[1]")
    if rows and cells and not visible(p).strip():
        row = rows[0]
        all_math = xp(row, "./w:tc//m:oMath[not(ancestor::m:oMath)]")
        if len(all_math) == 1:
            matches = []
            for cell in xp(row, "./w:tc"):
                if cell == cells[0] or xp(cell, "./w:tbl"):
                    continue
                cell_ps = xp(cell, "./w:p")
                number = label_number(visible(cell), any(item in seq_paragraphs for item in cell_ps))
                if number:
                    matches.append((number, [p, *cell_ps]))
            if len(matches) == 1:
                return matches[0]
    return None, [p]


def math_entries(root):
    seq_paragraphs = set()
    for node, code, _ in fields(root):
        if code and code[0] == "SEQ":
            seq_paragraphs.update(xp(node, "ancestor::w:p[1]"))
    entries = []
    for math in xp(root, "./w:body//m:oMath[not(ancestor::m:oMath or ancestor::w:txbxContent)]"):
        if xp(math, "ancestor::w:del | ancestor::w:moveFrom"):
            continue
        number, paragraphs = context_for_equation(math, seq_paragraphs)
        entries.append((math, number, paragraphs))
    return entries


def bookmark_report(stories):
    bookmarks = defaultdict(list)
    for part, root in stories.items():
        ends = Counter(end.get(tag("w", "id")) for end in xp(root, ".//w:bookmarkEnd"))
        order = {node: i for i, node in enumerate(root.iter())}
        end_nodes = {end.get(tag("w", "id")): end for end in xp(root, ".//w:bookmarkEnd")}
        starts = xp(root, ".//w:bookmarkStart")
        start_counts = Counter(node.get(tag("w", "id")) for node in starts)
        for node in starts:
            name = node.get(tag("w", "name"))
            key = node.get(tag("w", "id"))
            if name:
                end = end_nodes.get(key)
                valid = bool(key is not None and end is not None and start_counts[key] == ends[key] == 1
                             and order[node] < order[end])
                bookmarks[name.casefold()].append((part, node, end, valid))
    references = []
    for part, root in stories.items():
        for _, code, result in fields(root):
            if code and code[0] in {"REF", "PAGEREF"}:
                targets = bookmarks.get(code[1].casefold(), [])
                status = "ok" if len(targets) == 1 and targets[0][3] else (
                    "missing" if not targets else "duplicate" if len(targets) > 1 else "invalid_bookmark"
                )
                references.append(dict(part=part, field=code[0], target=code[1], status=status,
                                       cached_text=result))
    return bookmarks, references


def inspect_roots(stories):
    root = stories[MAIN]
    bookmarks, references = bookmark_report(stories)
    paragraphs = {node: i for i, node in enumerate(xp(root, "./w:body//w:p"), 1)}
    order = {node: i for i, node in enumerate(root.iter())}
    equations = []
    for math, number, locations in math_entries(root):
        anchors = []
        for targets in bookmarks.values():
            for part, start, end, valid in targets:
                if part != MAIN or not valid:
                    continue
                at = set(xp(start, "ancestor::w:p[1]") + xp(end, "ancestor::w:p[1]"))
                if at.intersection(locations) or order[start] < order[math] < order[end]:
                    anchors.append(start.get(tag("w", "name")))
        cache_mismatches = []
        for ref in references:
            if ref["field"] == "REF" and ref["target"].casefold() in {a.casefold() for a in anchors}:
                cached = label_number(ref["cached_text"], True)
                if number and cached and cached != number:
                    cache_mismatches.append(ref)
        equations.append({
            "number": number, "paragraph": paragraphs.get(locations[0]) if locations else None,
            "symbol_preview": "".join(math.itertext())[:160],
            "bookmarks": sorted(set(anchors)), "suspicious_ref_caches": cache_mismatches,
        })
    counts = Counter(item["number"] for item in equations if item["number"])
    text_mentions = Counter()
    for p in paragraphs:
        if not xp(p, ".//m:oMath"):
            text_mentions.update(normalized(match[1]) for match in MENTION.finditer(
                unicodedata.normalize("NFKC", visible(p))))
    tables = []
    for i, tbl in enumerate(xp(root, "./w:body//w:tbl[not(ancestor::w:tbl or ancestor::w:txbxContent)]"), 1):
        previous = tbl.getprevious()
        tables.append({"index": i, "preceding_paragraph": visible(previous) if previous is not None
                       and previous.tag == tag("w", "p") else "", "rows": len(xp(tbl, "./w:tr"))})
    return {
        "equations": equations, "duplicate_equation_numbers": sorted(k for k, v in counts.items() if v > 1),
        "bookmark_count": len(bookmarks), "reference_fields": references, "equation_text_mentions": dict(text_mentions),
        "plain_text_mention_candidates_without_native_number": sorted(set(text_mentions) - counts.keys()),
        "legacy_object_candidates_in_body": len(xp(root, ".//w:object")),
        "drawings_in_body": len(xp(root, ".//w:drawing | .//w:pict")),
        "tables": tables,
    }


def load_stories(archive):
    return {name: parse(archive.read(name)) for name in archive.namelist() if STORY.fullmatch(name)}


def equations_in_payload(root):
    if root.tag == tag("m", "oMath"):
        return [root]
    return xp(root, ".//m:oMath[not(ancestor::m:oMath)]")


def payload(args):
    src = parse((args.omml_file or args.mathml_file).read_bytes())
    if args.omml_file:
        if src.tag not in {tag("m", "oMath"), tag("m", "oMathPara")}:
            raise ValueError("OMML must have an oMath or oMathPara root.")
        roots = equations_in_payload(src)
    else:
        if src.tag != f"{{{MATHML}}}math":
            raise ValueError("Supply namespace-qualified Presentation MathML.")
        disallowed = {"annotation", "annotation-xml", "apply", "csymbol", "maction", "mglyph"}
        if any(not isinstance(e.tag, str) or etree.QName(e).namespace != MATHML
               or etree.QName(e).localname in disallowed for e in src.iter()):
            raise ValueError("MathML payload contains content outside the supported presentation subset.")
        stylesheet = args.xsl or next(
            (p for key in ("ProgramFiles", "ProgramFiles(x86)") if os.environ.get(key)
             for path in ("Microsoft Office/root/Office16/MML2OMML.XSL", "Microsoft Office/Office16/MML2OMML.XSL")
             if (p := Path(os.environ[key]) / path).is_file()), None)
        if not stylesheet:
            raise ValueError("Supply --xsl with a trusted local MML2OMML.XSL, or use --omml-file.")
        xsl = parse(stylesheet.read_bytes())
        transform = etree.XSLT(xsl, access_control=etree.XSLTAccessControl.DENY_ALL)
        roots = equations_in_payload(transform(src).getroot())
    if len(roots) != 1:
        raise ValueError("Replacement must produce exactly one Office Math object.")
    math = deepcopy(roots[0])
    if any(not isinstance(e.tag, str) or etree.QName(e).namespace not in {M, W} for e in math.iter()):
        raise ValueError("Unexpected namespace inside OMML.")
    if any(etree.QName(e).namespace == W and etree.QName(e).localname not in {"rPr", "rFonts", "b", "i",
               "color", "sz", "szCs", "lang", "rStyle", "rtl", "noProof", "vertAlign"} for e in math.iter()):
        raise ValueError("Replacement OMML contains unsupported Word markup.")
    if not xp(math, ".//m:t[normalize-space(.)]"):
        raise ValueError("Replacement equation is empty.")
    return math


def edit_equation(root, number, replacement, part):
    wanted = label_number(number) or normalized(number)
    candidates = [entry for entry in math_entries(root) if entry[1] == wanted]
    if len(candidates) != 1:
        raise ValueError(f"Equation {number!r}: expected one numbered native target, found {len(candidates)}.")
    math, _, paragraphs = candidates[0]
    if xp(math, REVISION) or xp(math, ".//w:ins | .//w:del | .//w:moveFrom | .//w:moveTo | "
                              ".//w:bookmarkStart | .//w:bookmarkEnd | .//w:fldSimple | .//w:fldChar | "
                              ".//w:commentRangeStart | .//w:commentRangeEnd | .//w:commentReference"):
        raise ValueError("Target intersects protected Word structures. Inspect and edit manually.")
    if any(xp(p, ".//w:del | .//w:ins | .//w:moveFrom | .//w:moveTo") for p in paragraphs):
        raise ValueError("Equation label or paragraph includes tracked changes. Inspect the intended version.")
    if part == "whole":
        replacement.tail = math.tail
        math.getparent().replace(math, replacement)
    else:
        fractions = xp(math, ".//m:f")
        if len(fractions) != 1:
            raise ValueError(f"Replacing the {part} requires exactly one fraction.")
        component = fractions[0].find(tag("m", "num" if part == "numerator" else "den"))
        if component is None:
            raise ValueError(f"Missing {part} in target fraction.")
        for child in list(component):
            if child.tag != tag("m", "argPr"):
                component.remove(child)
        component.extend(list(replacement))
    return wanted


def upsert(parent, name):
    item = parent.find(tag("w", name))
    if item is not None:
        return item
    item = etree.Element(tag("w", name))
    order = ORDER.get(etree.QName(parent).localname, "").split()
    if name in order:
        later = {tag("w", sibling) for sibling in order[order.index(name) + 1:]}
        for child in parent:
            if child.tag in later:
                child.addprevious(item)
                return item
    parent.append(item)
    return item


def properties(node, name):
    item = node.find(tag("w", name))
    if item is None:
        item = etree.Element(tag("w", name))
        node.insert(0, item)
    return item


def border_set(parent, name, style, width=0):
    child = etree.SubElement(parent, tag("w", name))
    child.set(tag("w", "val"), style)
    if style == "single":
        for key, value in {"sz": str(width), "space": "0", "color": "000000"}.items():
            child.set(tag("w", key), value)


def edit_table(root, selector, header_rows, outer, inner):
    tables = xp(root, "./w:body//w:tbl[not(ancestor::w:tbl or ancestor::w:txbxContent)]")
    if selector[0] == "index":
        i = selector[1]
        candidates = [tables[i-1]] if 1 <= i <= len(tables) else []
    else:
        # Captions like 表 2.1, 表 2-1, Table 2.1; no guessing if repeated.
        wanted = normalized(selector[1])
        candidates = []
        for tbl in tables:
            prev = tbl.getprevious()
            if prev is None or prev.tag != tag("w", "p"):
                continue
            match = re.match(r"(?:表|table)\s*(" + NUMBER + r")(?![\w\-]|\.\d)",
                             unicodedata.normalize("NFKC", visible(prev)), re.I | re.ASCII)
            if match and normalized(match[1]) == wanted:
                candidates.append(tbl)
    if len(candidates) != 1:
        raise ValueError(f"Table selector {selector[1]!r}: expected one target, found {len(candidates)}.")
    table = candidates[0]
    rows = xp(table, "./w:tr")
    if not 1 <= header_rows < len(rows):
        raise ValueError("A three-line table requires at least one header row and one body row.")
    if (xp(table, REVISION) or xp(table, "./w:tblPr/w:tblPrChange | ./w:tr/w:trPr/w:trPrChange | "
                                 "./w:tr/w:tc/w:tcPr/w:tcPrChange | ./w:tr/w:ins | ./w:tr/w:del")):
        raise ValueError("Target has tracked table formatting or structure changes.")
    if any(v.get(tag("w", "val")) != "restart" for v in xp(rows[header_rows], "./w:tc/w:tcPr/w:vMerge")):
        raise ValueError("A vertical merge crosses the proposed header/body boundary.")
    table_borders = upsert(properties(table, "tblPr"), "tblBorders")
    table_borders.clear()
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border_set(table_borders, side, "single" if side in {"top", "bottom"} else "nil", outer)
    for index, row in enumerate(rows):
        row_props = row.find(tag("w", "trPr"))
        if row_props is None and index < header_rows:
            row_props = etree.Element(tag("w", "trPr"))
            exception = row.find(tag("w", "tblPrEx"))
            if exception is None:
                row.insert(0, row_props)
            else:
                exception.addnext(row_props)
        if row_props is not None:
            upsert(row_props, "tblHeader").set(tag("w", "val"), "1" if index < header_rows else "0")
        for old in xp(row, "./w:tblPrEx/w:tblBorders"):
            old.getparent().remove(old)
        for cell in xp(row, "./w:tc"):
            borders = upsert(properties(cell, "tcPr"), "tcBorders")
            borders.clear()
            for side in ("top", "left", "bottom", "right", "insideH", "insideV", "tl2br", "tr2bl"):
                width = 0
                if side == "top" and index == 0 or side == "bottom" and index == len(rows) - 1:
                    width = outer
                elif side == "bottom" and index == header_rows - 1 or side == "top" and index == header_rows:
                    width = inner
                border_set(borders, side, "single" if width else "nil", width)
    return tables.index(table) + 1


def save_copy(archive, root, output):
    if output.suffix.lower() != ".docx":
        raise ValueError("Output must end in .docx.")
    data = serialize(root)
    created = False
    try:
        with output.open("xb") as handle:
            created = True
            with ZipFile(handle, "w") as target:
                target.comment = archive.comment
                for part in archive.infolist():
                    target.writestr(deepcopy(part), data if part.filename == MAIN else archive.read(part))
    except Exception:
        if created:
            output.unlink(missing_ok=True)
        raise


def run(args):
    with ZipFile(args.source) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or MAIN not in names:
            raise ValueError("Not a supported DOCX package.")
        stories = load_stories(archive)
        before = inspect_roots(stories)
        if args.action == "inspect":
            return before
        if any(name.startswith("_xmlsignatures/") for name in names):
            raise ValueError("A signed DOCX requires a separate signing workflow.")
        if args.source.resolve() == args.output.resolve() or args.output.exists():
            raise ValueError("Choose a new output path; existing files are never overwritten.")
        root = stories[MAIN]
        if args.action == "replace-equation":
            target = {"equation": edit_equation(root, args.number, payload(args), args.part), "part": args.part}
        else:
            selector = ("index", args.index) if args.index is not None else ("caption", args.caption)
            target = {"table": edit_table(root, selector, args.header_rows, args.outer, args.inner)}
        after = inspect_roots(stories)
        for key in ("reference_fields", "bookmark_count", "equation_text_mentions", "duplicate_equation_numbers"):
            if before[key] != after[key]:
                raise ValueError(f"Edit changed the {key} inventory.")
        if [e["number"] for e in before["equations"]] != [e["number"] for e in after["equations"]]:
            raise ValueError("Edit changed the equation number inventory.")
        save_copy(archive, root, args.output)
        return {"output": str(args.output), "target": target, "reference_field_count": len(after["reference_fields"]),
                "unchanged_reference_inventory": True,
                "existing_reference_warnings": [r for r in after["reference_fields"] if r["status"] != "ok"],
                "equations": after["equations"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    inspect = sub.add_parser("inspect", help="Read-only equation, reference and table inventory")
    inspect.add_argument("source", type=Path)
    eq = sub.add_parser("replace-equation", help="Replace one numbered native Word equation")
    eq.add_argument("source", type=Path)
    eq.add_argument("output", type=Path)
    eq.add_argument("--number", required=True)
    inputs = eq.add_mutually_exclusive_group(required=True)
    inputs.add_argument("--omml-file", type=Path)
    inputs.add_argument("--mathml-file", type=Path)
    eq.add_argument("--xsl", type=Path)
    eq.add_argument("--part", choices=("whole", "numerator", "denominator"), default="whole")
    table = sub.add_parser("three-line-table", help="Apply three horizontal rules to one table")
    table.add_argument("source", type=Path)
    table.add_argument("output", type=Path)
    pick = table.add_mutually_exclusive_group(required=True)
    pick.add_argument("--index", type=int)
    pick.add_argument("--caption")
    table.add_argument("--header-rows", type=int, default=1)
    table.add_argument("--outer", type=int, choices=range(2, 33), default=12, metavar="2..32")
    table.add_argument("--inner", type=int, choices=range(2, 33), default=6, metavar="2..32")
    args = parser.parse_args()
    try:
        # JSON escaping keeps output readable as UTF-8-independent protocol on Windows.
        print(json.dumps(run(args), ensure_ascii=True, indent=2))
    except (ValueError, OSError, KeyError, etree.LxmlError) as error:
        print(f"docx-workbench: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
