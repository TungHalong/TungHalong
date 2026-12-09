"""V0.9.5 local template discovery. Synthetic files only; suggestions, not approval."""
import hashlib
import json
import re
from io import BytesIO
from pathlib import Path

MAX_FILE = 2 * 1024 * 1024
MAX_TEXT = 120000
MAX_PAGES = 30
MAX_FIELDS = 100
MARK = re.compile(r"\{\{([A-Z][A-Z0-9_]{0,39})\}\}")
LABEL = re.compile(r"^\s*([^:{}\n]{2,100}?)\s*:\s*(?:[._\s…-]*)$")
KEY = re.compile(r"^[a-z][a-z0-9_]{0,39}$")


def pdf_blocks(data):
    if not data.startswith(b"%PDF-"):
        raise ValueError("Not a PDF")
    try:
        from pypdf import PdfReader
    except ImportError as e:
        raise ValueError("Install pypdf for local PDF text extraction") from e
    reader = PdfReader(BytesIO(data), strict=True)
    if reader.is_encrypted:
        raise ValueError("Encrypted PDF not supported")
    if len(reader.pages) > MAX_PAGES:
        raise ValueError("PDF exceeds page limit")
    blocks, empty, total = [], [], 0
    for i, page in enumerate(reader.pages, 1):
        text = page.extract_text() or ""
        if not text.strip():
            empty.append(i)
        total += len(text)
        if total > MAX_TEXT:
            raise ValueError("Extracted text too large")
        for j, line in enumerate(text.splitlines(), 1):
            if line.strip():
                blocks.append({"location": f"page:{i}:line:{j}", "text": line})
    return blocks, empty


def candidates(blocks):
    fields = {}
    total = 0
    for block in blocks:
        text, loc = block["text"], block["location"]
        total += len(text)
        if total > MAX_TEXT:
            raise ValueError("Template text too large")
        for m in MARK.finditer(text):
            key = m.group(1).lower()
            if key in ("constructor", "prototype", "__proto__"):
                raise ValueError("Reserved field key")
            row = fields.setdefault(key, {
                "key": key, "label": m.group(1).replace("_", " "),
                "kind": "explicit_marker", "locations": [], "marker": m.group(1),
                "status": "needs_review"
            })
            if loc not in row["locations"]:
                row["locations"].append(loc)
        hint = LABEL.fullmatch(text)
        if hint:
            label = " ".join(hint.group(1).split())
            key = "hint_" + hashlib.sha256(label.casefold().encode()).hexdigest()[:16]
            row = fields.setdefault(key, {
                "key": key, "label": label, "kind": "blank_label_hint",
                "locations": [], "marker": None, "status": "needs_review"
            })
            if loc not in row["locations"]:
                row["locations"].append(loc)
        if len(fields) > MAX_FIELDS:
            raise ValueError("Too many field candidates")
    return list(fields.values())


def office_structure(data, kind):
    """Structural inventory only. No formula evaluation or layout rendering."""
    from studio.office_templates import archive, xml, W, S, text_group
    _, parts = archive(data)
    result = {"tables": [], "sheets": [], "headings": [], "truncated": False}
    budget = 1500
    if kind == "docx":
        root = xml(parts["word/document.xml"])
        ns = {"w": W}
        for idx, p in enumerate(root.iter(f"{{{W}}}p"), 1):
            style = p.find(f"{{{W}}}pPr/{{{W}}}pStyle")
            value = style.get(f"{{{W}}}val", "") if style is not None else ""
            if value.lower().startswith(("heading", "title")):
                result["headings"].append({"paragraph": idx, "style": value,
                    "text": text_group(p.xpath(".//w:t", namespaces=ns))[:200]})
                if len(result["headings"]) >= 100:
                    result["truncated"] = True
                    break
        for ti, table in enumerate(root.iter(f"{{{W}}}tbl"), 1):
            if ti > 50 or budget <= 0:
                result["truncated"] = True
                break
            rows = []
            for ri, row in enumerate(table.findall(f"{{{W}}}tr"), 1):
                if ri > 100 or budget <= 0:
                    result["truncated"] = True
                    break
                before = row.find(f"{{{W}}}trPr/{{{W}}}gridBefore")
                col = 1 + (int(before.get(f"{{{W}}}val", "0")) if before is not None else 0)
                cells = []
                for cell in row.findall(f"{{{W}}}tc"):
                    if budget <= 0:
                        result["truncated"] = True
                        break
                    span = cell.find(f"{{{W}}}tcPr/{{{W}}}gridSpan")
                    width = int(span.get(f"{{{W}}}val", "1")) if span is not None else 1
                    if not 1 <= width <= 1000:
                        raise ValueError("Invalid Word grid span")
                    vm = cell.find(f"{{{W}}}tcPr/{{{W}}}vMerge")
                    cells.append({"column": col, "span": width,
                        "verticalMerge": vm.get(f"{{{W}}}val", "continue") if vm is not None else None,
                        "text": text_group(cell.xpath("./w:p//w:t", namespaces=ns))[:200]})
                    col += width
                    budget -= 1
                rows.append({"row": ri, "cells": cells})
            result["tables"].append({"index": ti, "rows": rows})
    elif kind == "xlsx":
        ns = {"s": S}
        shared = []
        if "xl/sharedStrings.xml" in parts:
            root = xml(parts["xl/sharedStrings.xml"])
            shared = [text_group(x.xpath("./s:t|./s:r/s:t", namespaces=ns)) for x in root.findall(f"{{{S}}}si")]
        for name in sorted(parts):
            if not re.fullmatch(r"xl/worksheets/sheet\d+\.xml", name):
                continue
            if len(result["sheets"]) >= 30 or budget <= 0:
                result["truncated"] = True
                break
            root = xml(parts[name])
            merges = [m.get("ref", "") for m in root.xpath("./s:mergeCells/s:mergeCell", namespaces=ns)]
            cells = []
            for c in root.xpath(".//s:sheetData/s:row/s:c", namespaces=ns):
                if budget <= 0:
                    result["truncated"] = True
                    break
                value = c.findtext(f"{{{S}}}v") or ""
                if c.get("t") == "s":
                    index = int(value)
                    if not 0 <= index < len(shared):
                        raise ValueError("Invalid shared string index")
                    value = shared[index]
                elif c.get("t") == "inlineStr":
                    value = text_group(c.xpath("./s:is/s:t|./s:is/s:r/s:t", namespaces=ns))
                cells.append({"address": c.get("r", ""), "type": c.get("t", "n"),
                    "text": value[:200], "hasFormula": c.find(f"{{{S}}}f") is not None})
                budget -= 1
            result["sheets"].append({"part": name, "merges": merges[:500], "cells": cells})
            if len(merges) > 500:
                result["truncated"] = True
    return result


def scan_template(data, kind, *, synthetic=False):
    if synthetic is not True:
        raise ValueError("Synthetic templates only")
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_FILE:
        raise ValueError("File empty or larger than 2 MiB")
    if kind in ("docx", "xlsx"):
        # Reuse the existing hardened OOXML scanner; no original-file mutation.
        from studio.office_templates import scan
        info = scan(data, kind)
        blocks, empty = info["blocks"], []
        structure = office_structure(data, kind)
    elif kind == "pdf":
        blocks, empty = pdf_blocks(data)
        structure = {"tables": [], "sheets": [], "headings": [], "truncated": False}
    else:
        raise ValueError("Use DOCX, XLSX or PDF")
    fields = candidates(blocks)
    warnings = ["Suggestions only; compare every location with original template.",
                "All proposed fields default to text; administrator must confirm types."]
    if kind == "xlsx":
        warnings.append("Shared-string locations may identify a string index, not an individual cell.")
    if empty:
        warnings.append("Pages without extractable text require manual review or OCR: " + ", ".join(map(str, empty)))
    if not fields:
        warnings.append("No supported marker or blank-label candidate found; map manually.")
    return {"schema": 1, "kind": kind, "sha256": hashlib.sha256(data).hexdigest(),
            "status": "draft_unverified", "candidates": fields,
            "blocks": blocks[:500], "blocksTruncated": len(blocks) > 500,
            "pagesWithoutText": empty, "warnings": warnings, "structure": structure}


def draft_fields(report, selected):
    if report.get("status") != "draft_unverified" or not isinstance(selected, list):
        raise ValueError("Use an unverified discovery report and explicit selection")
    if not selected or len(selected) != len(set(selected)):
        raise ValueError("Select distinct candidates")
    by_key = {f["key"]: f for f in report["candidates"]}
    out = []
    for key in selected:
        if not isinstance(key, str) or not KEY.fullmatch(key) or key not in by_key:
            raise ValueError("Unknown candidate")
        f = by_key[key]
        out.append({"key": key, "label": f["label"], "section": "Thông tin",
                    "subsection": "Trường đề xuất", "type": "text",
                    "required": False, "options": []})
    return out


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description="Discover synthetic template fields without changing originals.")
    p.add_argument("file", type=Path)
    p.add_argument("--synthetic", action="store_true", required=True)
    args = p.parse_args()
    if args.file.stat().st_size > MAX_FILE:
        p.error("File larger than 2 MiB")
    report = scan_template(args.file.read_bytes(), args.file.suffix.lower()[1:], synthetic=args.synthetic)
    print(json.dumps(report, ensure_ascii=False, indent=2))
