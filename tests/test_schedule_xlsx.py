from __future__ import annotations

import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

import openpyxl

from layout import PLUGIN

SCRIPT = PLUGIN / "skills" / "build-evidence-chronology" / "scripts" / "build_schedule_xlsx.py"
SPEC = importlib.util.spec_from_file_location("build_schedule_xlsx", SCRIPT)
assert SPEC and SPEC.loader
BUILDER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = BUILDER
SPEC.loader.exec_module(BUILDER)


class ScheduleXlsxTests(unittest.TestCase):
    def test_builds_all_six_kinds_with_default_headers_and_metadata_sheet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for kind in BUILDER.KINDS:
                with self.subTest(kind=kind):
                    out = Path(tmp) / f"{kind}.xlsx"
                    default_cols = BUILDER.DEFAULT_HEADERS[kind]
                    sample_row = [f"{kind}-val-{i}" for i in range(len(default_cols))]
                    sample_row[-1] = "High"
                    payload = {
                        "title": f"Test {kind}",
                        "matter": "Matter 2026-001",
                        "jurisdiction": "NSW",
                        "prepared_date": "2026-12-16",
                        "summary": "Synthetic test payload.",
                        "review_gate": "DRAFT - HUMAN REVIEW REQUIRED",
                        "rows": [sample_row],
                        "warnings": ["Synthetic warning"],
                        "notes": ["Synthetic note"],
                    }
                    result = BUILDER.build_workbook(kind, payload, out)
                    self.assertEqual(result["status"], "OK")
                    self.assertEqual(result["kind"], kind)
                    self.assertEqual(result["rows"], 1)
                    self.assertEqual(result["sheets"], ["Schedule", "Metadata & Gate"])
                    self.assertEqual(len(result["sha256"]), 64)

                    wb = openpyxl.load_workbook(out)
                    self.assertEqual(wb.sheetnames, ["Schedule", "Metadata & Gate"])
                    ws = wb["Schedule"]
                    self.assertEqual(ws.freeze_panes, "A2")
                    self.assertTrue(ws.auto_filter.ref)
                    headers = [ws.cell(row=1, column=i + 1).value for i in range(len(default_cols))]
                    self.assertEqual(headers, default_cols)
                    self.assertEqual(ws.cell(row=2, column=1).value, f"{kind}-val-0")
                    meta = wb["Metadata & Gate"]
                    meta_map = {meta.cell(row=r, column=1).value: meta.cell(row=r, column=2).value for r in range(2, meta.max_row + 1)}
                    self.assertEqual(meta_map["Title"], f"Test {kind}")
                    self.assertEqual(meta_map["Kind"], kind)
                    self.assertEqual(meta_map["Matter"], "Matter 2026-001")
                    self.assertEqual(meta_map["Warning 1"], "Synthetic warning")
                    self.assertEqual(meta_map["Note 1"], "Synthetic note")

    def test_accepts_docx_tables_schema_and_refuses_overwrite_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "contract-review.xlsx"
            payload = {
                "title": "Contract Review Matrix",
                "matter_label": "Example MSA",
                "generated_on": "2026-12-16",
                "tables": [
                    {
                        "columns": ["Issue ID", "Clause", "Severity", "Status"],
                        "rows": [
                            ["ISS-1", "12.1", "High", "Pending review"],
                            ["ISS-2", "14.2", "Low", "Accepted"],
                        ],
                    }
                ],
            }
            res = BUILDER.build_workbook("contract_review", payload, out)
            self.assertEqual(res["status"], "OK")
            self.assertEqual(res["rows"], 2)
            with self.assertRaises(FileExistsError):
                BUILDER.build_workbook("contract_review", payload, out, force=False)
            res2 = BUILDER.build_workbook("contract_review", payload, out, force=True)
            self.assertEqual(res2["status"], "OK")

    def test_fails_closed_when_openpyxl_is_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            inp = Path(tmp) / "in.json"
            out = Path(tmp) / "out.xlsx"
            inp.write_text(json.dumps({"title": "Test", "rows": []}), encoding="utf-8")
            buf = io.StringIO()
            with mock.patch.object(BUILDER, "_import_openpyxl", return_value=None):
                with redirect_stdout(buf):
                    code = BUILDER.main(["--kind", "chronology", "--input", str(inp), "--output", str(out)])
            self.assertEqual(code, 2)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["status"], "UNAVAILABLE")
            self.assertEqual(payload["missing"], ["openpyxl"])
            self.assertFalse(out.exists())

            cap_buf = io.StringIO()
            with mock.patch.object(BUILDER, "_import_openpyxl", return_value=None):
                with redirect_stdout(cap_buf):
                    cap_code = BUILDER.main(["--check-capabilities"])
            self.assertEqual(cap_code, 2)
            self.assertEqual(json.loads(cap_buf.getvalue())["status"], "UNAVAILABLE")

    def test_neutralises_formula_injection_and_literal_prefixes_in_both_sheets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "safe.xlsx"
            payload = {
                "title": "=HYPERLINK(\"http://evil\",\"click\")",
                "matter": "@SUM(A1)",
                "summary": "=== Note ===",
                "headers": ["Item", "Formula", "Header", "Plus", "Minus", "At"],
                "rows": [
                    [
                        "ROW-1",
                        "=HYPERLINK(\"http://evil\",\"click\")",
                        "=== Note ===",
                        "+1+1",
                        "-10",
                        "@SUM(A1)",
                    ],
                    [
                        "ROW-2",
                        "\t=CMD()",
                        "\r+2+2",
                        "  -5",
                        "plain text",
                        42,
                    ],
                ],
                "warnings": ["+WARNING"],
                "notes": ["-NOTE"],
            }
            result = BUILDER.build_workbook("issue_matrix", payload, out)
            self.assertEqual(result["status"], "OK")
            wb = openpyxl.load_workbook(out, data_only=False)
            for sheet_name in ("Schedule", "Metadata & Gate"):
                ws = wb[sheet_name]
                for row in ws.iter_rows():
                    for cell in row:
                        self.assertNotEqual(cell.data_type, "f", f"{sheet_name}!{cell.coordinate}={cell.value!r}")
                        if isinstance(cell.value, str):
                            self.assertEqual(cell.data_type, "s")
                            self.assertFalse(cell.value.startswith(("=", "+", "-", "@", "\t", "\r")))
            ws = wb["Schedule"]
            self.assertEqual(ws["B2"].value, "'=HYPERLINK(\"http://evil\",\"click\")")
            self.assertEqual(ws["C2"].value, "'=== Note ===")
            self.assertEqual(ws["D2"].value, "'+1+1")
            self.assertEqual(ws["E2"].value, "'-10")
            self.assertEqual(ws["F2"].value, "'@SUM(A1)")
            self.assertEqual(ws["F3"].value, 42)


if __name__ == "__main__":
    unittest.main()
