from __future__ import annotations

import re
import unittest

import yaml

from layout import PLUGIN

SCHEMA = PLUGIN / "references" / "practice-context-schema.md"
GUIDE = PLUGIN / "references" / "profile-guide.md"
STARTERS = PLUGIN / "references" / "starter-profiles.md"
SETUP = PLUGIN / "skills" / "setup" / "SKILL.md"


class PracticeContextTests(unittest.TestCase):
    def test_schema_defines_shared_fields_and_all_area_keys(self) -> None:
        text = SCHEMA.read_text(encoding="utf-8")
        for field in (
            "identifier:",
            "version:",
            "status: draft",
            "approved_by:",
            "approved_date:",
            "jurisdictions:",
            "registry_holiday_table:",
            "responsible_lawyer:",
            "confirmer:",
            "diary_system:",
        ):
            self.assertIn(field, text)
        for key in (
            "`deadlines`",
            "`employment`",
            "`drafting`",
            "`contract_review`",
            "`consumer_competition`",
            "`corporations_governance`",
            "`ai_governance`",
            "`aml_ctf`",
            "`triage`",
        ):
            self.assertIn(key, text)
        self.assertIn("standalone area profile", text)
        self.assertIn("Never store client names", text)

    def test_guide_and_setup_link_unified_schema(self) -> None:
        self.assertIn("practice-context-schema.md", GUIDE.read_text(encoding="utf-8"))
        self.assertIn("practice-context-schema.md", SETUP.read_text(encoding="utf-8"))
        self.assertIn("practice-context-v1.md", SETUP.read_text(encoding="utf-8"))

    def test_unified_starters_parse_as_valid_yaml_with_blank_approvals(self) -> None:
        text = STARTERS.read_text(encoding="utf-8")
        section = text.split("## Unified practice context starters", 1)[1].split("## Litigation deadlines", 1)[0]
        blocks = re.findall(r"```yaml\n(.*?)```", section, flags=re.DOTALL)
        self.assertEqual(len(blocks), 3)
        for block in blocks:
            parsed = yaml.safe_load(block)
            self.assertEqual(parsed["profile"]["status"], "draft")
            self.assertIsNone(parsed["profile"]["approved_by"])
            self.assertIsNone(parsed["profile"]["approved_date"])
            self.assertIn("practice", parsed)
            self.assertIn("areas", parsed)


if __name__ == "__main__":
    unittest.main()
