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
    elif kind == "pdf":
        blocks, empty = pdf_blocks(data)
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
            "pagesWithoutText": empty, "warnings": warnings}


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
