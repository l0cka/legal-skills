from __future__ import annotations

import importlib.util
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from layout import PLUGIN

SCRIPT = PLUGIN / "skills" / "build-negotiation-redline-memo" / "scripts" / "apply_docx_redline.py"
SPEC = importlib.util.spec_from_file_location("apply_docx_redline", SCRIPT)
assert SPEC and SPEC.loader
REDLINER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = REDLINER
SPEC.loader.exec_module(REDLINER)

W_NS = REDLINER.W_NS


def write_raw_paragraphs(path: Path, body_xml: str) -> None:
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        "</Types>"
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="word/document.xml"/>'
        "</Relationships>"
    )
    doc_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"/>'
    )
    doc_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W_NS}"><w:body>{body_xml}</w:body></w:document>'
    )
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("word/_rels/document.xml.rels", doc_rels)
        zf.writestr("word/document.xml", doc_xml)


def write_sample_contract(path: Path, paragraphs: list[list[str]]) -> None:
    body = []
    for runs in paragraphs:
        run_xml = "".join(f'<w:r><w:t xml:space="preserve">{r}</w:t></w:r>' for r in runs)
        body.append(f"<w:p>{run_xml}</w:p>")
    write_raw_paragraphs(path, "".join(body))


class DocxRedlineTests(unittest.TestCase):
    def test_applies_word_level_tracked_changes_and_comments_leaving_source_intact(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "contract-redline.docx"
            write_sample_contract(
                src,
                [
                    ["12.1 The Supplier's liability is ", "capped at 1 month's fees."],
                    ["13.1 This agreement is governed by New South Wales law."],
                ],
            )
            payload = {
                "author": "Legal Review",
                "edits": [
                    {
                        "id": "ISS-1",
                        "current_text": "capped at 1 month's fees",
                        "proposed_text": "capped at 12 months' fees",
                        "comment": "Aligns with customer playbook preferred liability cap.",
                    }
                ],
            }
            result = REDLINER.apply_redlines(src, payload, dst)
            self.assertEqual(result["status"], "created")
            self.assertEqual(result["granularity"], "word")
            self.assertEqual(result["diff_engine"], "difflib")
            self.assertTrue(result["source_unchanged"])
            self.assertEqual(result["comments_added"], 1)
            with zipfile.ZipFile(dst, "r") as zf:
                doc = zf.read("word/document.xml").decode("utf-8")
                comments = zf.read("word/comments.xml").decode("utf-8")
                ct = zf.read("[Content_Types].xml").decode("utf-8")
                rels = zf.read("word/_rels/document.xml.rels").decode("utf-8")
                root = ET.fromstring(doc)
                ET.fromstring(comments)
                del_texts = [el.text for el in root.iter(REDLINER.qn("delText"))]
                ins_texts = [
                    t.text
                    for ins in root.iter(REDLINER.qn("ins"))
                    for t in ins.iter(REDLINER.qn("t"))
                ]
                plain_texts = [
                    t.text
                    for p in root.iter(REDLINER.qn("p"))
                    for r in p.findall(REDLINER.qn("r"))
                    for t in r.findall(REDLINER.qn("t"))
                ]
                self.assertEqual(del_texts, ["1", "month's"])
                self.assertEqual(ins_texts, ["12", "months'"])
                self.assertIn("capped at ", plain_texts)
                self.assertIn(" fees", plain_texts)
                self.assertIn("commentRangeStart", doc)
                self.assertIn("customer playbook preferred liability cap", comments)
                self.assertIn("/word/comments.xml", ct)
                self.assertIn("comments.xml", rels)

    def test_block_granularity_replaces_entire_span_and_reports_block_engine(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "contract-block.docx"
            write_sample_contract(
                src,
                [["12.1 The Supplier's liability is ", "capped at 1 month's fees."]],
            )
            payload = {
                "author": "Legal Review",
                "edits": [
                    {
                        "id": "ISS-1",
                        "current_text": "capped at 1 month's fees",
                        "proposed_text": "capped at 12 months' fees",
                    }
                ],
            }
            result = REDLINER.apply_redlines(src, payload, dst, granularity="block")
            self.assertEqual(result["status"], "created")
            self.assertEqual(result["granularity"], "block")
            self.assertEqual(result["diff_engine"], "block")
            self.assertTrue(result["source_unchanged"])
            with zipfile.ZipFile(dst, "r") as zf:
                root = ET.fromstring(zf.read("word/document.xml"))
                del_texts = [el.text for el in root.iter(REDLINER.qn("delText"))]
                ins_texts = [
                    t.text
                    for ins in root.iter(REDLINER.qn("ins"))
                    for t in ins.iter(REDLINER.qn("t"))
                ]
                self.assertEqual(del_texts, ["capped at 1 month's fees"])
                self.assertEqual(ins_texts, ["capped at 12 months' fees"])

    def test_cli_accepts_granularity_option(self) -> None:
        parsed_default = REDLINER.parse_args(["--source", "a.docx", "--output", "b.docx"])
        self.assertEqual(parsed_default.granularity, "word")
        parsed_block = REDLINER.parse_args(["--source", "a.docx", "--output", "b.docx", "--granularity", "block"])
        self.assertEqual(parsed_block.granularity, "block")

    def test_fails_closed_on_missing_or_ambiguous_clause_and_refuses_in_place_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "out.docx"
            write_sample_contract(src, [["Repeated clause text."], ["Repeated clause text."]])
            with self.assertRaises(ValueError):
                REDLINER.apply_redlines(src, {"edits": [{"current_text": "x", "proposed_text": "y"}]}, src)
            refused = REDLINER.apply_redlines(
                src,
                {"edits": [{"id": "E1", "current_text": "Repeated clause text.", "proposed_text": "Changed."}]},
                dst,
            )
            self.assertEqual(refused["status"], "refused")
            self.assertFalse(dst.exists())
            self.assertEqual(len(refused["ambiguous"]), 1)

    def test_applies_multiple_non_overlapping_edits_and_comments_on_same_paragraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "multi.docx"
            write_sample_contract(
                src,
                [
                    [
                        "12.1 Supplier must pay within 7 days and liability is capped at 1 month's fees under NSW law."
                    ]
                ],
            )
            payload = {
                "author": "Legal Review",
                "edits": [
                    {
                        "id": "E2",
                        "current_text": "1 month's fees",
                        "proposed_text": "12 months' fees",
                        "comment": "Raise cap to 12 months.",
                    },
                    {
                        "id": "E1",
                        "current_text": "7 days",
                        "proposed_text": "30 days",
                        "comment": "Align payment term to 30 days.",
                    },
                ],
            }
            result = REDLINER.apply_redlines(src, payload, dst)
            self.assertEqual(result["status"], "created")
            self.assertEqual(result["comments_added"], 2)
            self.assertEqual(len(result["applied"]), 2)
            with zipfile.ZipFile(dst, "r") as zf:
                doc_root = ET.fromstring(zf.read("word/document.xml"))
                comments_root = ET.fromstring(zf.read("word/comments.xml"))
                del_texts = [el.text for el in doc_root.iter(REDLINER.qn("delText"))]
                ins_texts = [
                    t.text
                    for ins in doc_root.iter(REDLINER.qn("ins"))
                    for t in ins.iter(REDLINER.qn("t"))
                ]
                plain_texts = "".join(
                    t.text or ""
                    for p in doc_root.iter(REDLINER.qn("p"))
                    for r in p.findall(REDLINER.qn("r"))
                    for t in r.findall(REDLINER.qn("t"))
                )
                self.assertIn("7", del_texts)
                self.assertIn("1", del_texts)
                self.assertIn("month's", del_texts)
                self.assertIn("30", ins_texts)
                self.assertIn("12", ins_texts)
                self.assertIn("months'", ins_texts)
                self.assertIn("12.1 Supplier must pay within ", plain_texts)
                self.assertIn(" and liability is capped at ", plain_texts)
                self.assertIn(" under NSW law.", plain_texts)
                starts = list(doc_root.iter(REDLINER.qn("commentRangeStart")))
                ends = list(doc_root.iter(REDLINER.qn("commentRangeEnd")))
                refs = list(doc_root.iter(REDLINER.qn("commentReference")))
                self.assertEqual(len(starts), 2)
                self.assertEqual(len(ends), 2)
                self.assertEqual(len(refs), 2)
                comment_bodies = ["".join(c.itertext()) for c in comments_root.iter(REDLINER.qn("comment"))]
                self.assertIn("Align payment term to 30 days.", comment_bodies)
                self.assertIn("Raise cap to 12 months.", comment_bodies)

    def test_refuses_overlapping_edits_on_same_paragraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "overlap.docx"
            write_sample_contract(src, [["The Supplier must indemnify the Customer for all loss."]])
            payload = {
                "edits": [
                    {"id": "E1", "current_text": "must indemnify the Customer", "proposed_text": "indemnifies Customer"},
                    {"id": "E2", "current_text": "indemnify the Customer for all loss", "proposed_text": "indemnify for direct loss"},
                ]
            }
            refused = REDLINER.apply_redlines(src, payload, dst)
            self.assertEqual(refused["status"], "refused")
            self.assertFalse(dst.exists())
            self.assertEqual(len(refused["ambiguous"]), 1)
            self.assertIn("overlapping", refused["ambiguous"][0]["reason"])

    def test_refuses_repeated_substring_within_one_paragraph(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "contract.docx"
            dst = Path(tmp) / "repeat.docx"
            write_sample_contract(src, [["Notice within 5 days, and final response within 5 days."]])
            refused = REDLINER.apply_redlines(
                src,
                {"edits": [{"id": "E1", "current_text": "5 days", "proposed_text": "10 days"}]},
                dst,
            )
            self.assertEqual(refused["status"], "refused")
            self.assertFalse(dst.exists())
            self.assertEqual(len(refused["ambiguous"]), 1)
            self.assertIn("multiple times", refused["ambiguous"][0]["reason"])

    def test_refuses_target_paragraph_with_preexisting_markup_or_tracked_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for label, body_xml in (
                (
                    "hyperlink",
                    '<w:p><w:r><w:t xml:space="preserve">See </w:t></w:r>'
                    '<w:hyperlink><w:r><w:t>terms</w:t></w:r></w:hyperlink>'
                    '<w:r><w:t xml:space="preserve"> for 7 days notice.</w:t></w:r></w:p>',
                ),
                (
                    "ins",
                    '<w:p><w:r><w:t xml:space="preserve">Notice is 7 days </w:t></w:r>'
                    '<w:ins w:id="1" w:author="Prior" w:date="2026-01-01T00:00:00Z">'
                    '<w:r><w:t>only</w:t></w:r></w:ins></w:p>',
                ),
            ):
                with self.subTest(markup=label):
                    src = Path(tmp) / f"{label}.docx"
                    dst = Path(tmp) / f"{label}-out.docx"
                    write_raw_paragraphs(src, body_xml)
                    refused = REDLINER.apply_redlines(
                        src,
                        {"edits": [{"id": "E1", "current_text": "7 days", "proposed_text": "14 days"}]},
                        dst,
                    )
                    self.assertEqual(refused["status"], "refused")
                    self.assertFalse(dst.exists())
                    self.assertEqual(len(refused["unsupported_markup"]), 1)
                    self.assertIn(label, refused["unsupported_markup"][0]["tags"])


if __name__ == "__main__":
    unittest.main()
