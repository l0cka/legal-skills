from __future__ import annotations

import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from layout import PLUGIN

SCRIPT = PLUGIN / "skills" / "build-evidence-chronology" / "scripts" / "render_docx_preview.py"
SPEC = importlib.util.spec_from_file_location("render_docx_preview", SCRIPT)
assert SPEC and SPEC.loader
RENDERER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = RENDERER
SPEC.loader.exec_module(RENDERER)

DOCX_SCRIPT = PLUGIN / "skills" / "build-evidence-chronology" / "scripts" / "build_evidence_docx.py"
DOCX_SPEC = importlib.util.spec_from_file_location("build_evidence_docx_for_preview", DOCX_SCRIPT)
assert DOCX_SPEC and DOCX_SPEC.loader
DOCX_BUILDER = importlib.util.module_from_spec(DOCX_SPEC)
sys.modules[DOCX_SPEC.name] = DOCX_BUILDER
DOCX_SPEC.loader.exec_module(DOCX_BUILDER)


class DocxPreviewRendererTests(unittest.TestCase):
    def test_check_capabilities_reports_unavailable_when_tools_missing(self) -> None:
        buf = io.StringIO()
        with (
            mock.patch.object(RENDERER.shutil, "which", return_value=None),
            mock.patch.object(RENDERER, "_try_import_pdf2image", return_value=None),
        ):
            with redirect_stdout(buf):
                code = RENDERER.main(["--check-capabilities"])
        self.assertEqual(code, 2)
        payload = json.loads(buf.getvalue())
        self.assertEqual(payload["status"], "UNAVAILABLE")
        self.assertIn("soffice", payload["missing"])
        self.assertIn("pdftoppm", payload["missing"])

    def test_render_fails_closed_when_soffice_absent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "sample.docx"
            docx_path.write_bytes(b"placeholder")
            out_dir = Path(tmp) / "preview"
            buf = io.StringIO()
            with (
                mock.patch.object(RENDERER.shutil, "which", return_value=None),
                mock.patch.object(RENDERER, "_try_import_pdf2image", return_value=None),
            ):
                with redirect_stdout(buf):
                    code = RENDERER.main(["--input", str(docx_path), "--output-dir", str(out_dir)])
            self.assertEqual(code, 2)
            self.assertEqual(json.loads(buf.getvalue())["status"], "UNAVAILABLE")

    def test_mocked_soffice_and_pdftoppm_success_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "memo.docx"
            docx_path.write_bytes(b"docx-content")
            out_dir = Path(tmp) / "pages"

            def fake_run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
                if "soffice" in cmd[0]:
                    (out_dir / "memo.pdf").write_bytes(b"%PDF-1.4\n%%EOF\n")
                elif "pdftoppm" in cmd[0]:
                    (out_dir / "memo-page-1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with (
                mock.patch.object(RENDERER, "_find_soffice", return_value="/usr/bin/soffice"),
                mock.patch.object(RENDERER, "_find_pdftoppm", return_value="/usr/bin/pdftoppm"),
                mock.patch.object(RENDERER.subprocess, "run", side_effect=fake_run),
            ):
                result = RENDERER.render_preview(docx_path, out_dir, dpi=150, max_pages=5)

            self.assertEqual(result["status"], "OK")
            self.assertEqual(result["page_count"], 1)
            self.assertEqual(result["docx_bytes"], len(b"docx-content"))
            self.assertGreater(result["pdf_bytes"], 0)
            self.assertTrue(result["images"][0].endswith("memo-page-1.png"))

    def test_live_render_when_soffice_and_pdftoppm_are_installed(self) -> None:
        if RENDERER.check_capabilities()["status"] != "OK":
            self.skipTest("soffice or pdftoppm not installed")
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "chronology.docx"
            out_dir = Path(tmp) / "preview"
            DOCX_BUILDER.build_docx(
                {
                    "title": "Preview Smoke Test",
                    "tables": [{"columns": ["Date", "Event"], "rows": [["2026-03-01", "Executed"]]}],
                },
                docx_path,
            )
            result = RENDERER.render_preview(docx_path, out_dir, dpi=72, max_pages=2)
            self.assertEqual(result["status"], "OK")
            self.assertGreaterEqual(result["page_count"], 1)
            self.assertTrue(Path(result["pdf"]).is_file())
            self.assertTrue(Path(result["images"][0]).is_file())

    def test_handles_bracketed_filename_and_passes_double_dash_to_pdftoppm(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            docx_path = Path(tmp) / "Exhibit [A].docx"
            docx_path.write_bytes(b"docx-content")
            out_dir = Path(tmp) / "preview"
            captured: list[list[str]] = []

            def fake_run(cmd: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
                captured.append(list(cmd))
                if "soffice" in cmd[0]:
                    (out_dir / "Exhibit [A].pdf").write_bytes(b"%PDF-1.4\n%%EOF\n")
                elif "pdftoppm" in cmd[0]:
                    (out_dir / "Exhibit [A]-page-1.png").write_bytes(b"\x89PNG\r\n\x1a\n")
                return subprocess.CompletedProcess(cmd, 0, "", "")

            with (
                mock.patch.object(RENDERER, "_find_soffice", return_value="/usr/bin/soffice"),
                mock.patch.object(RENDERER, "_find_pdftoppm", return_value="/usr/bin/pdftoppm"),
                mock.patch.object(RENDERER.subprocess, "run", side_effect=fake_run),
            ):
                result = RENDERER.render_preview(docx_path, out_dir, dpi=150, max_pages=5)

            self.assertEqual(result["status"], "OK")
            self.assertEqual(result["page_count"], 1)
            self.assertTrue(result["images"][0].endswith("Exhibit [A]-page-1.png"))
            pdftoppm_cmd = [c for c in captured if "pdftoppm" in c[0]][0]
            self.assertIn("--", pdftoppm_cmd)
            self.assertEqual(pdftoppm_cmd[pdftoppm_cmd.index("--") + 1], str(out_dir / "Exhibit [A].pdf"))

            if RENDERER.check_capabilities()["status"] == "OK":
                live_docx = Path(tmp) / "Live Exhibit [A].docx"
                live_out = Path(tmp) / "live-preview"
                DOCX_BUILDER.build_docx(
                    {
                        "title": "Bracketed Filename Live Test",
                        "tables": [{"columns": ["Item"], "rows": [["Exhibit [A]"]]}],
                    },
                    live_docx,
                )
                live_res = RENDERER.render_preview(live_docx, live_out, dpi=72, max_pages=2)
                self.assertEqual(live_res["status"], "OK")
                self.assertGreaterEqual(live_res["page_count"], 1)
                self.assertTrue(Path(live_res["images"][0]).is_file())


if __name__ == "__main__":
    unittest.main()
