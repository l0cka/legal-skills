#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any

KINDS = (
    "chronology",
    "document_index",
    "privilege_log",
    "inconsistency_map",
    "issue_matrix",
    "contract_review",
)

DEFAULT_HEADERS: dict[str, list[str]] = {
    "chronology": [
        "Event ID",
        "Date",
        "Event",
        "Participants",
        "Source & Pinpoint",
        "Character",
        "Review Note",
    ],
    "document_index": [
        "Doc ID",
        "Date",
        "Document Type",
        "Author / Sender",
        "Recipients",
        "Summary",
        "Source / Bates",
        "Review Status",
    ],
    "privilege_log": [
        "Log ID",
        "Doc ID",
        "Date",
        "Author",
        "Recipients",
        "Basis of Claim",
        "Privilege Status",
        "Redaction / Withheld",
        "Review Note",
    ],
    "inconsistency_map": [
        "Issue ID",
        "Topic",
        "Source A & Pinpoint",
        "Statement A",
        "Source B & Pinpoint",
        "Statement B",
        "Severity",
        "Review Note",
    ],
    "issue_matrix": [
        "Issue ID",
        "Category",
        "Issue",
        "Clause / Source",
        "Position",
        "Severity",
        "Status",
        "Owner / Decision Gate",
    ],
    "contract_review": [
        "Issue ID",
        "Clause",
        "Topic",
        "Current Position",
        "Playbook Position",
        "Risk / Severity",
        "Proposed Redline",
        "Approval Status",
    ],
}

DEFAULT_REVIEW_GATE = (
    "DRAFT - HUMAN REVIEW REQUIRED. Verify every row, source pinpoint, and classification before reliance."
)

ACCENT_RED = re.compile(
    r"\b(high|critical|severe|red|escalate|reject|withheld|privileged|blocked|non-compliant|unverified)\b",
    re.IGNORECASE,
)
ACCENT_AMBER = re.compile(
    r"\b(medium|moderate|amber|yellow|partial|qualified|review|pending|disputed|flag|conditional|uncertain)\b",
    re.IGNORECASE,
)
ACCENT_GREEN = re.compile(
    r"\b(low|minor|green|ok|verified|approved|accepted|waived|non-privileged|resolved|aligned)\b",
    re.IGNORECASE,
)

ACCENT_HEADER_RE = re.compile(
    r"(severity|risk|status|privilege|review|approval|priority|rating|outcome|character)",
    re.IGNORECASE,
)


def _import_openpyxl() -> Any:
    try:
        import openpyxl

        return openpyxl
    except ImportError:
        return None


def _unavailable_payload() -> dict[str, Any]:
    return {
        "status": "UNAVAILABLE",
        "missing": ["openpyxl"],
        "error": "openpyxl is not installed; install openpyxl or produce the Markdown/Word deliverable instead.",
    }


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _normalize_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.strip().lower()).strip("_")


def _extract_table(payload: dict[str, Any], kind: str) -> tuple[list[str], list[list[Any]]]:
    raw_headers = payload.get("headers")
    raw_rows = payload.get("rows")

    if (raw_headers is None or raw_rows is None) and isinstance(payload.get("tables"), list) and payload["tables"]:
        first_table = payload["tables"][0]
        if isinstance(first_table, dict):
            if raw_headers is None:
                raw_headers = first_table.get("columns") or first_table.get("headers")
            if raw_rows is None:
                raw_rows = first_table.get("rows")

    if raw_headers is None:
        headers = list(DEFAULT_HEADERS[kind])
    elif isinstance(raw_headers, list) and raw_headers:
        headers = [str(h) for h in raw_headers]
    else:
        raise ValueError("'headers' must be a non-empty list when provided")

    if raw_rows is None:
        raw_rows = []
    if not isinstance(raw_rows, list):
        raise ValueError("'rows' must be a list")

    norm_keys = [_normalize_key(h) for h in headers]
    normalized_rows: list[list[Any]] = []
    for row in raw_rows:
        if isinstance(row, dict):
            lookup = {_normalize_key(str(k)): v for k, v in row.items()}
            normalized_rows.append(["" if lookup.get(nk) is None else lookup.get(nk) for nk in norm_keys])
        elif isinstance(row, list):
            padded = list(row) + [""] * max(0, len(headers) - len(row))
            normalized_rows.append(["" if cell is None else cell for cell in padded[: len(headers)]])
        else:
            raise ValueError("each entry in 'rows' must be a list or object")

    return headers, normalized_rows


def _parse_deterministic_timestamp(prepared_date: str) -> dt.datetime:
    try:
        parsed = dt.date.fromisoformat(prepared_date[:10])
        return dt.datetime(parsed.year, parsed.month, parsed.day, 0, 0, 0)
    except ValueError:
        return dt.datetime(2026, 1, 1, 0, 0, 0)


def _cell_accent(value: Any, header: str) -> tuple[str, str] | None:
    if not ACCENT_HEADER_RE.search(header):
        return None
    text = str(value or "")
    if not text.strip():
        return None
    if ACCENT_RED.search(text):
        return ("FEE2E2", "991B1B")
    if ACCENT_AMBER.search(text):
        return ("FEF3C7", "92400E")
    if ACCENT_GREEN.search(text):
        return ("DCFCE7", "166534")
    return None


FORMULA_PREFIXES = ("=", "+", "-", "@", "\t", "\r")


def _sanitize_cell_value(value: Any) -> Any:
    if isinstance(value, str) and (
        value.startswith(FORMULA_PREFIXES) or value.lstrip().startswith(FORMULA_PREFIXES)
    ):
        return "'" + value
    return value


def _coerce_list(value: Any) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value if str(v).strip()]
    text = str(value).strip()
    return [text] if text else []


def build_workbook(
    kind: str,
    payload: dict[str, Any],
    output_path: Path,
    *,
    force: bool = False,
) -> dict[str, Any]:
    if kind not in KINDS:
        raise ValueError(f"unsupported kind {kind!r}; expected one of {', '.join(KINDS)}")
    if not isinstance(payload, dict):
        raise ValueError("input payload must be a JSON object")
    if output_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite existing file without --force: {output_path}")

    openpyxl = _import_openpyxl()
    if openpyxl is None:
        return _unavailable_payload()

    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    headers, rows = _extract_table(payload, kind)
    title = str(payload.get("title") or kind.replace("_", " ").title())
    matter = str(payload.get("matter") or payload.get("matter_label") or "Matter not supplied")
    jurisdiction = str(payload.get("jurisdiction") or "Not supplied")
    prepared_date = str(payload.get("prepared_date") or payload.get("generated_on") or dt.date.today().isoformat())
    summary = str(payload.get("summary") or payload.get("scope") or "")
    review_gate = str(payload.get("review_gate") or payload.get("status_banner") or DEFAULT_REVIEW_GATE)
    warnings = _coerce_list(payload.get("warnings"))
    notes = _coerce_list(payload.get("notes"))

    if isinstance(payload.get("sections"), list):
        for section in payload["sections"]:
            if isinstance(section, dict):
                heading = str(section.get("heading") or "").strip()
                items = section.get("items")
                if isinstance(items, list):
                    for item in items:
                        notes.append(f"{heading}: {item}" if heading else str(item))
                elif section.get("text"):
                    text = str(section["text"])
                    notes.append(f"{heading}: {text}" if heading else text)

    wb = openpyxl.Workbook()
    ts = _parse_deterministic_timestamp(prepared_date)
    wb.properties.creator = "legal-skills"
    wb.properties.lastModifiedBy = "legal-skills"
    wb.properties.title = title
    wb.properties.subject = f"{kind} | {matter}"
    wb.properties.created = ts
    wb.properties.modified = ts

    ws = wb.active
    ws.title = "Schedule"

    thin = Side(border_style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    header_fill = PatternFill(start_color="1F3A5F", end_color="1F3A5F", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="1F2933")
    zebra_fill = PatternFill(start_color="F7F9FB", end_color="F7F9FB", fill_type="solid")
    white_fill = PatternFill(start_color="FFFFFF", end_color="FFFFFF", fill_type="solid")
    header_align = Alignment(horizontal="left", vertical="center", wrap_text=True)
    body_align = Alignment(horizontal="left", vertical="top", wrap_text=True)

    safe_headers = [_sanitize_cell_value(h) for h in headers]
    ws.append(safe_headers)
    ws.row_dimensions[1].height = 24
    for col_idx in range(1, len(safe_headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = border
        if isinstance(cell.value, str):
            cell.data_type = "s"

    for row_offset, row_values in enumerate(rows, start=2):
        safe_row = [_sanitize_cell_value(val) for val in row_values]
        ws.append(safe_row)
        base_fill = zebra_fill if row_offset % 2 == 1 else white_fill
        for col_idx, val in enumerate(row_values, start=1):
            cell = ws.cell(row=row_offset, column=col_idx)
            cell.alignment = body_align
            cell.border = border
            if isinstance(cell.value, str):
                cell.data_type = "s"
            accent = _cell_accent(val, headers[col_idx - 1])
            if accent is not None:
                bg, fg = accent
                cell.fill = PatternFill(start_color=bg, end_color=bg, fill_type="solid")
                cell.font = Font(name="Calibri", size=10, bold=True, color=fg)
            else:
                cell.fill = base_fill
                cell.font = body_font

    ws.freeze_panes = "A2"
    last_col_letter = get_column_letter(max(len(headers), 1))
    last_row_num = max(len(rows) + 1, 1)
    ws.auto_filter.ref = f"A1:{last_col_letter}{last_row_num}"

    for col_idx, header in enumerate(headers, start=1):
        lengths = [len(header)]
        for row_values in rows:
            cell_str = str(row_values[col_idx - 1])
            first_line = max((len(line) for line in cell_str.splitlines()), default=0)
            lengths.append(first_line)
        width = max(12, min(48, max(lengths) + 4))
        ws.column_dimensions[get_column_letter(col_idx)].width = width

    meta = wb.create_sheet(title="Metadata & Gate")
    meta.append(["Field", "Value"])
    meta.row_dimensions[1].height = 24
    for col_idx in (1, 2):
        cell = meta.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = header_align
        cell.border = border

    meta_rows: list[tuple[str, str]] = [
        ("Title", title),
        ("Kind", kind),
        ("Matter", matter),
        ("Jurisdiction", jurisdiction),
        ("Prepared Date", prepared_date),
        ("Summary", summary),
        ("Review Gate", review_gate),
        ("Row Count", str(len(rows))),
    ]
    for idx, warning in enumerate(warnings, start=1):
        meta_rows.append((f"Warning {idx}", warning))
    for idx, note in enumerate(notes, start=1):
        meta_rows.append((f"Note {idx}", note))

    key_font = Font(name="Calibri", size=10, bold=True, color="1F3A5F")
    gate_fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
    gate_font = Font(name="Calibri", size=10, bold=True, color="991B1B")

    for row_idx, (field, value) in enumerate(meta_rows, start=2):
        meta.append([_sanitize_cell_value(field), _sanitize_cell_value(value)])
        k_cell = meta.cell(row=row_idx, column=1)
        v_cell = meta.cell(row=row_idx, column=2)
        k_cell.font = key_font
        k_cell.alignment = body_align
        k_cell.border = border
        k_cell.fill = zebra_fill
        if isinstance(k_cell.value, str):
            k_cell.data_type = "s"
        v_cell.alignment = body_align
        v_cell.border = border
        if isinstance(v_cell.value, str):
            v_cell.data_type = "s"
        if field == "Review Gate":
            v_cell.fill = gate_fill
            v_cell.font = gate_font
        else:
            v_cell.fill = white_fill
            v_cell.font = body_font

    meta.freeze_panes = "A2"
    meta.column_dimensions["A"].width = 22
    meta.column_dimensions["B"].width = 76

    output_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            dir=output_path.parent,
            prefix=".tmp-",
            suffix=".xlsx",
            delete=False,
        ) as handle:
            tmp_path = Path(handle.name)
        wb.save(tmp_path)
        os.replace(tmp_path, output_path)
    except Exception:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
        raise

    return {
        "status": "OK",
        "kind": kind,
        "output": str(output_path),
        "rows": len(rows),
        "sheets": [ws.title, meta.title],
        "sha256": _file_sha256(output_path),
    }


def check_capabilities() -> dict[str, Any]:
    if _import_openpyxl() is None:
        return _unavailable_payload()
    return {
        "status": "OK",
        "capabilities": {"openpyxl": True},
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build a formatted two-sheet Excel (.xlsx) legal schedule from structured JSON."
    )
    parser.add_argument("--kind", choices=KINDS)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--check-capabilities", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.check_capabilities:
        result = check_capabilities()
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "OK" else 2

    if not args.kind or not args.output:
        print(
            json.dumps({"status": "error", "message": "--kind and --output are required unless --check-capabilities is set"}, indent=2),
            file=sys.stderr,
        )
        return 1

    if _import_openpyxl() is None:
        print(json.dumps(_unavailable_payload(), indent=2))
        return 2

    try:
        raw = args.input.read_text(encoding="utf-8") if args.input else sys.stdin.read()
        payload = json.loads(raw)
        result = build_workbook(args.kind, payload, args.output, force=args.force)
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    if result["status"] == "UNAVAILABLE":
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
