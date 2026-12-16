from __future__ import annotations

import hashlib
import importlib.util
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from layout import PLUGIN

SCRIPT = PLUGIN / "skills" / "build-evidence-chronology" / "scripts" / "extract_pdf_bundle.py"
SPEC = importlib.util.spec_from_file_location("extract_pdf_bundle", SCRIPT)
assert SPEC and SPEC.loader
EXTRACTOR = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = EXTRACTOR
SPEC.loader.exec_module(EXTRACTOR)


def build_minimal_pdf(pages_text: list[str]) -> bytes:
    objects: list[bytes] = []
    num_pages = len(pages_text)
    font_obj_num = 3 + 2 * num_pages
    kids = " ".join(f"{3 + 2 * i} 0 R" for i in range(num_pages))
    objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")
    objects.append(f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {num_pages} >>\nendobj\n".encode("ascii"))

    for idx, text in enumerate(pages_text):
        page_num = 3 + 2 * idx
        content_num = page_num + 1
        escaped = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        stream = f"BT /F1 12 Tf 72 720 Td ({escaped}) Tj ET\n".encode("ascii")
        objects.append(
            f"{page_num} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            f"/Resources << /Font << /F1 {font_obj_num} 0 R >> >> /Contents {content_num} 0 R >>\nendobj\n".encode(
                "ascii"
            )
        )
        objects.append(
            f"{content_num} 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii")
            + stream
            + b"endstream\nendobj\n"
        )

    objects.append(
        f"{font_obj_num} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n".encode("ascii")
    )

    out = bytearray(b"%PDF-1.4\n")
    offsets: list[int] = []
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)

    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


class PdfBundleExtractorTests(unittest.TestCase):
    def test_extracts_real_minimal_pdf_with_bates_ids_and_sha256(self) -> None:
        if EXTRACTOR.select_engine() is None:
            self.skipTest("no offline PDF backend available in environment")
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "exhibit.pdf"
            out_json = Path(tmp) / "bundle.json"
            pdf_bytes = build_minimal_pdf(
                [
                    "Agreement dated 1 March 2026 ref ABC-000123 and EX-01.",
                    "Schedule attachment DOC.001.002.0003 second page.",
                ]
            )
            pdf_path.write_bytes(pdf_bytes)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = EXTRACTOR.main([str(tmp), "--output", str(out_json)])
            self.assertEqual(code, 0)
            result = json.loads(buf.getvalue())
            self.assertEqual(result["status"], "OK")
            self.assertEqual(result["document_count"], 1)
            doc = result["documents"][0]
            self.assertEqual(doc["filename"], "exhibit.pdf")
            self.assertEqual(doc["sha256"], hashlib.sha256(pdf_bytes).hexdigest())
            self.assertEqual(doc["size_bytes"], len(pdf_bytes))
            self.assertEqual(doc["page_count"], 2)
            self.assertEqual(len(doc["pages"]), 2)
            self.assertEqual(doc["bates_ids"], ["ABC-000123", "EX-01", "DOC.001.002.0003"])
            self.assertIn("Agreement dated 1 March 2026", doc["pages"][0]["text"])
            self.assertTrue(out_json.is_file())

            limited = EXTRACTOR.extract_bundle([pdf_path], max_pages=1)
            self.assertEqual(len(limited["documents"][0]["pages"]), 1)

    def test_fails_closed_when_all_backends_are_unavailable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            pdf_path = Path(tmp) / "sample.pdf"
            pdf_path.write_bytes(build_minimal_pdf(["Ref ABC-000123"]))
            empty_backends = {
                "pdfplumber": False,
                "pypdf": False,
                "pikepdf+pdftotext": False,
                "pdftotext": False,
            }
            buf = io.StringIO()
            with mock.patch.object(EXTRACTOR, "detect_backends", return_value=empty_backends):
                with redirect_stdout(buf):
                    code = EXTRACTOR.main([str(pdf_path)])
            self.assertEqual(code, 2)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["status"], "UNAVAILABLE")
            self.assertIn("pdftotext", payload["missing"])

            cap_buf = io.StringIO()
            with mock.patch.object(EXTRACTOR, "detect_backends", return_value=empty_backends):
                with redirect_stdout(cap_buf):
                    cap_code = EXTRACTOR.main(["--check-capabilities"])
            self.assertEqual(cap_code, 2)
            self.assertEqual(json.loads(cap_buf.getvalue())["status"], "UNAVAILABLE")

    def test_unavailable_payload_checks_pikepdf_spec_and_cli_passes_double_dash(self) -> None:
        empty_backends = {
            "pdfplumber": False,
            "pypdf": False,
            "pikepdf+pdftotext": False,
            "pdftotext": False,
        }
        with mock.patch.object(EXTRACTOR.importlib.util, "find_spec", return_value=object()):
            payload_with_pikepdf = EXTRACTOR._unavailable_payload(empty_backends)
        self.assertNotIn("pikepdf", payload_with_pikepdf["missing"])
        self.assertIn("pdftotext", payload_with_pikepdf["missing"])

        with mock.patch.object(EXTRACTOR.importlib.util, "find_spec", return_value=None):
            payload_without_pikepdf = EXTRACTOR._unavailable_payload(empty_backends)
        self.assertIn("pikepdf", payload_without_pikepdf["missing"])

        captured: list[list[str]] = []

        def fake_run(cmd: list[str], **kwargs):
            captured.append(list(cmd))
            if cmd[0] == "pdftotext":
                return mock.Mock(returncode=0, stdout="Ref ABC-000123\x0c", stderr="")
            return mock.Mock(returncode=0, stdout="Pages:          1\nTitle:          Test\n", stderr="")

        with tempfile.TemporaryDirectory() as tmp:
            dash_pdf = Path(tmp) / "-leading-dash.pdf"
            dash_pdf.write_bytes(build_minimal_pdf(["Ref ABC-000123"]))
            with (
                mock.patch.object(EXTRACTOR.shutil, "which", return_value="/usr/bin/tool"),
                mock.patch.object(EXTRACTOR.subprocess, "run", side_effect=fake_run),
            ):
                pages, meta, count = EXTRACTOR._extract_with_pdftotext(dash_pdf, None)
        self.assertEqual(count, 1)
        self.assertEqual(meta["Title"], "Test")
        self.assertEqual(len(pages), 1)
        self.assertEqual(captured[0][captured[0].index("--") + 1], str(dash_pdf))
        self.assertEqual(captured[1][captured[1].index("--") + 1], str(dash_pdf))


if __name__ == "__main__":
    unittest.main()
