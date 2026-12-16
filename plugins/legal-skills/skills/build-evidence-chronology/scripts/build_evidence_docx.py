#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML_NS = "http://www.w3.org/XML/1998/namespace"

CONTENT_TYPES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>
  <Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>
  <Override PartName="/word/header1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"/>
  <Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/>
</Types>
"""

RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>
</Relationships>
"""

DOCUMENT_RELS_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/header" Target="header1.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/>
</Relationships>
"""

STYLES_XML = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
  <w:docDefaults>
    <w:rPrDefault>
      <w:rPr>
        <w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>
        <w:sz w:val="20"/>
        <w:szCs w:val="20"/>
        <w:color w:val="1F2933"/>
      </w:rPr>
    </w:rPrDefault>
  </w:docDefaults>
  <w:style w:type="paragraph" w:default="1" w:styleId="Normal">
    <w:name w:val="Normal"/>
    <w:pPr><w:spacing w:after="100" w:line="240" w:lineRule="auto"/></w:pPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading1">
    <w:name w:val="heading 1"/>
    <w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:before="200" w:after="80"/><w:keepNext/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="28"/><w:color w:val="1F3A5F"/></w:rPr>
  </w:style>
  <w:style w:type="paragraph" w:styleId="Heading2">
    <w:name w:val="heading 2"/>
    <w:basedOn w:val="Normal"/>
    <w:pPr><w:spacing w:before="160" w:after="60"/><w:keepNext/></w:pPr>
    <w:rPr><w:b/><w:sz w:val="23"/><w:color w:val="1F3A5F"/></w:rPr>
  </w:style>
</w:styles>
"""


def xml_text(value: Any) -> str:
    return escape("" if value is None else str(value))


def paragraph_xml(
    text: str,
    *,
    style: str | None = None,
    bold: bool = False,
    color: str | None = None,
    size: int | None = None,
    align: str | None = None,
) -> str:
    ppr_parts: list[str] = []
    if style:
        ppr_parts.append(f'<w:pStyle w:val="{xml_text(style)}"/>')
    if align:
        ppr_parts.append(f'<w:jc w:val="{xml_text(align)}"/>')
    ppr = f"<w:pPr>{''.join(ppr_parts)}</w:pPr>" if ppr_parts else ""

    rpr_parts: list[str] = []
    if bold:
        rpr_parts.append("<w:b/>")
    if color:
        rpr_parts.append(f'<w:color w:val="{xml_text(color)}"/>')
    if size is not None:
        rpr_parts.append(f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>')
    rpr = f"<w:rPr>{''.join(rpr_parts)}</w:rPr>" if rpr_parts else ""

    lines = str(text).split("\n")
    runs: list[str] = []
    for idx, line in enumerate(lines):
        if idx > 0:
            runs.append("<w:r><w:br/></w:r>")
        runs.append(f'<w:r>{rpr}<w:t xml:space="preserve">{xml_text(line)}</w:t></w:r>')
    return f"<w:p>{ppr}{''.join(runs)}</w:p>"


def table_xml(columns: list[str], rows: list[list[Any]], page_width_dxa: int) -> str:
    col_count = max(len(columns), 1)
    col_width = max(page_width_dxa // col_count, 900)
    grid = "".join(f'<w:gridCol w:w="{col_width}"/>' for _ in range(col_count))

    tbl_pr = (
        "<w:tblPr>"
        f'<w:tblW w:w="{page_width_dxa}" w:type="dxa"/>'
        "<w:tblLayout w:type=\"fixed\"/>"
        "<w:tblBorders>"
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="CBD5E1"/>'
        '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        "</w:tblBorders>"
        "<w:tblCellMar>"
        '<w:top w:w="80" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
        '<w:bottom w:w="80" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
        "</w:tblCellMar>"
        "</w:tblPr>"
    )

    header_cells = []
    for col in columns:
        header_cells.append(
            "<w:tc>"
            f'<w:tcPr><w:tcW w:w="{col_width}" w:type="dxa"/>'
            '<w:shd w:val="clear" w:color="auto" w:fill="1F3A5F"/></w:tcPr>'
            + paragraph_xml(str(col), bold=True, color="FFFFFF", size=19)
            + "</w:tc>"
        )
    header_row = "<w:tr><w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" + "".join(header_cells) + "</w:tr>"

    body_rows = []
    for r_idx, row in enumerate(rows):
        padded = list(row) + [""] * max(0, col_count - len(row))
        fill = "F7F9FB" if r_idx % 2 == 1 else "FFFFFF"
        cells = []
        for cell in padded[:col_count]:
            cells.append(
                "<w:tc>"
                f'<w:tcPr><w:tcW w:w="{col_width}" w:type="dxa"/>'
                f'<w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>'
                + paragraph_xml("" if cell is None else str(cell), size=19)
                + "</w:tc>"
            )
        body_rows.append("<w:tr><w:trPr><w:cantSplit/></w:trPr>" + "".join(cells) + "</w:tr>")

    return f"<w:tbl>{tbl_pr}<w:tblGrid>{grid}</w:tblGrid>{header_row}{''.join(body_rows)}</w:tbl>"


def header_xml(banner: str) -> str:
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:hdr xmlns:w="{W_NS}">'
        + paragraph_xml(banner, bold=True, color="991B1B", size=18, align="right")
        + "</w:hdr>"
    )


def footer_xml(matter_label: str, generated_on: str) -> str:
    text = f"{matter_label}  |  Generated {generated_on}  |  DRAFT - HUMAN REVIEW REQUIRED"
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:ftr xmlns:w="{W_NS}">'
        + paragraph_xml(text, color="64748B", size=16, align="left")
        + "</w:ftr>"
    )


def validate_spec(spec: dict[str, Any]) -> None:
    if not isinstance(spec, dict):
        raise ValueError("input payload must be a JSON object")
    if not str(spec.get("title", "")).strip():
        raise ValueError("input payload requires a non-empty 'title'")
    tables = spec.get("tables")
    if not isinstance(tables, list) or not tables:
        raise ValueError("input payload requires at least one table in 'tables'")
    for idx, tbl in enumerate(tables):
        if not isinstance(tbl, dict) or not tbl.get("columns") or not isinstance(tbl.get("rows"), list):
            raise ValueError(f"tables[{idx}] requires 'columns' and 'rows'")


def build_docx(spec: dict[str, Any], output_path: Path, *, force: bool = False) -> dict[str, Any]:
    validate_spec(spec)
    if output_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite existing file without --force: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    orientation = str(spec.get("orientation", "landscape")).lower()
    if orientation not in ("landscape", "portrait"):
        raise ValueError("orientation must be 'landscape' or 'portrait'")
    if orientation == "landscape":
        pg_w, pg_h, margin = 16838, 11906, 900
        pg_sz = f'<w:pgSz w:w="{pg_w}" w:h="{pg_h}" w:orient="landscape"/>'
    else:
        pg_w, pg_h, margin = 11906, 16838, 1080
        pg_sz = f'<w:pgSz w:w="{pg_w}" w:h="{pg_h}"/>'
    usable_width = pg_w - (2 * margin)

    status_banner = str(spec.get("status_banner") or "DRAFT - HUMAN REVIEW REQUIRED")
    matter_label = str(spec.get("matter_label") or "Matter label not supplied")
    generated_on = str(spec.get("generated_on") or dt.date.today().isoformat())

    body_parts: list[str] = [
        paragraph_xml(status_banner, bold=True, color="991B1B", size=20),
        paragraph_xml(str(spec["title"]), style="Heading1"),
        paragraph_xml(f"Matter: {matter_label}", bold=True),
    ]

    if spec.get("scope"):
        body_parts.append(paragraph_xml("Scope and supplied-source limitation", style="Heading2"))
        body_parts.append(paragraph_xml(str(spec["scope"])))

    total_rows = 0
    for tbl in spec["tables"]:
        if tbl.get("heading"):
            body_parts.append(paragraph_xml(str(tbl["heading"]), style="Heading2"))
        columns = [str(c) for c in tbl["columns"]]
        rows = tbl["rows"]
        total_rows += len(rows)
        body_parts.append(table_xml(columns, rows, usable_width))
        body_parts.append(paragraph_xml(""))

    for section in spec.get("sections", []):
        if not isinstance(section, dict):
            continue
        if section.get("heading"):
            body_parts.append(paragraph_xml(str(section["heading"]), style="Heading2"))
        items = section.get("items")
        if isinstance(items, list):
            for item in items:
                body_parts.append(paragraph_xml(f"- {item}"))
        elif section.get("text"):
            body_parts.append(paragraph_xml(str(section["text"])))

    sect_pr = (
        "<w:sectPr>"
        '<w:headerReference w:type="default" r:id="rId2"/>'
        '<w:footerReference w:type="default" r:id="rId3"/>'
        f"{pg_sz}"
        f'<w:pgMar w:top="{margin}" w:right="{margin}" w:bottom="{margin}" w:left="{margin}" '
        'w:header="450" w:footer="450" w:gutter="0"/>'
        "</w:sectPr>"
    )

    document_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W_NS}" xmlns:r="{R_NS}">'
        f"<w:body>{''.join(body_parts)}{sect_pr}</w:body>"
        "</w:document>"
    )

    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=output_path.parent,
            prefix=".tmp-",
            suffix=".docx",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
        with zipfile.ZipFile(tmp_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
            archive.writestr("_rels/.rels", RELS_XML)
            archive.writestr("word/_rels/document.xml.rels", DOCUMENT_RELS_XML)
            archive.writestr("word/styles.xml", STYLES_XML)
            archive.writestr("word/header1.xml", header_xml(status_banner))
            archive.writestr("word/footer1.xml", footer_xml(matter_label, generated_on))
            archive.writestr("word/document.xml", document_xml)
        with zipfile.ZipFile(tmp_path, "r") as check_archive:
            ET.fromstring(check_archive.read("word/document.xml"))
            ET.fromstring(check_archive.read("word/header1.xml"))
            ET.fromstring(check_archive.read("word/footer1.xml"))
        os.replace(tmp_path, output_path)
    except Exception:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
        raise

    return {
        "status": "created",
        "output": str(output_path),
        "orientation": orientation,
        "tables": len(spec["tables"]),
        "rows": total_rows,
        "verified_xml": True,
        "disclaimer": "DRAFT - HUMAN REVIEW REQUIRED. Verify visual formatting and every source pinpoint before reliance.",
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a formatted A4 Word (.docx) evidence deliverable from structured JSON using Python stdlib only."
    )
    parser.add_argument("--input", type=Path, help="Input JSON file (defaults to stdin)")
    parser.add_argument("--output", type=Path, required=True, help="Destination .docx path")
    parser.add_argument("--force", action="store_true", help="Allow overwriting an existing output file")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        raw = args.input.read_text(encoding="utf-8") if args.input else sys.stdin.read()
        spec = json.loads(raw)
        result = build_docx(spec, args.output, force=args.force)
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
