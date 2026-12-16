from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from unittest import mock

from layout import PLUGIN

SCRIPT = PLUGIN / "skills" / "build-evidence-chronology" / "scripts" / "build_evidence_docx.py"
SPEC = importlib.util.spec_from_file_location("build_evidence_docx", SCRIPT)
assert SPEC and SPEC.loader
BUILDER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = BUILDER
SPEC.loader.exec_module(BUILDER)


class EvidenceDocxBuilderTests(unittest.TestCase):
    def sample_spec(self) -> dict:
        return {
            "title": "Evidence Chronology",
            "matter_label": "Example Commercial Dispute",
            "orientation": "landscape",
            "scope": "Covers supplied documents DOC-001 and DOC-002 only.",
            "tables": [
                {
                    "heading": "Chronology",
                    "columns": ["Event ID", "Date", "Event", "Source & Pinpoint", "Character"],
                    "rows": [
                        ["EV-001", "2026-03-01 (as written: 1 March 2026)", "Agreement executed", "DOC-001 p 1", "contemporaneous record"],
                        ["EV-002", "2026-03-10", "Notice of breach sent", "DOC-002 p 2", "contemporaneous record"],
                    ],
                }
            ],
            "sections": [
                {"heading": "Evidence gaps", "items": ["Email attachment referenced in DOC-002 not supplied."]}
            ],
        }

    def test_builds_valid_landscape_docx_with_repeating_headers_and_draft_banner(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "chronology.docx"
            result = BUILDER.build_docx(self.sample_spec(), out)
            self.assertEqual(result["status"], "created")
            self.assertEqual(result["rows"], 2)
            self.assertTrue(result["verified_xml"])
            with zipfile.ZipFile(out, "r") as zf:
                doc_xml = zf.read("word/document.xml").decode("utf-8")
                hdr_xml = zf.read("word/header1.xml").decode("utf-8")
                ET.fromstring(doc_xml)
                self.assertIn("w:tblHeader", doc_xml)
                self.assertIn("w:cantSplit", doc_xml)
                self.assertIn('w:orient="landscape"', doc_xml)
                self.assertIn("DRAFT - HUMAN REVIEW REQUIRED", hdr_xml)
                self.assertIn("Agreement executed", doc_xml)

    def test_refuses_overwrite_without_force(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "chronology.docx"
            BUILDER.build_docx(self.sample_spec(), out)
            with self.assertRaises(FileExistsError):
                BUILDER.build_docx(self.sample_spec(), out, force=False)
            overwritten = BUILDER.build_docx(self.sample_spec(), out, force=True)
            self.assertEqual(overwritten["status"], "created")

    def test_rejects_missing_title_or_tables(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "bad.docx"
            with self.assertRaises(ValueError):
                BUILDER.build_docx({"title": "", "tables": []}, out)

    def test_atomic_write_leaves_no_partial_output_or_temp_file_on_xml_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "broken.docx"
            with mock.patch.object(BUILDER.ET, "fromstring", side_effect=ET.ParseError("malformed")):
                with self.assertRaises(ET.ParseError):
                    BUILDER.build_docx(self.sample_spec(), out)
            self.assertFalse(out.exists())
            self.assertEqual(list(Path(tmp).glob(".tmp-*.docx")), [])


if __name__ == "__main__":
    unittest.main()
