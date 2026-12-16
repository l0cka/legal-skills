from __future__ import annotations

import unittest
from pathlib import Path

from layout import PLUGIN

ROOT = Path(__file__).resolve().parents[1]
AREA = "corporations-governance"


class AustralianCorporationsGovernancePluginTests(unittest.TestCase):
    # Structural conventions are covered by test_plugin_structure.py; this
    # file keeps only the plugin's legal invariants.

    def test_board_record_skill_prohibits_invented_events_and_actions(self) -> None:
        text = (PLUGIN / "skills" / "prepare-board-decision-record" / "SKILL.md").read_text(encoding="utf-8")
        lowered = text.lower()
        for control in ("never invent attendance", "never\nbackdate", "draft – not approved"):
            self.assertIn(control, lowered)

    def test_calendar_prohibits_guessed_deadlines_and_filing(self) -> None:
        text = (PLUGIN / "skills" / "maintain-corporations-governance-calendar" / "SKILL.md").read_text(encoding="utf-8")
        lowered = text.lower()
        for control in ("cached deadline", "use\n`tbc`", "never rely on", "create a regulator filing"):
            self.assertIn(control, lowered)

    def test_regulatory_notice_preserves_secrecy_and_lpp_without_advising_refusal(self) -> None:
        text = " ".join(
            (PLUGIN / "skills" / "respond-regulatory-notice" / "SKILL.md").read_text(encoding="utf-8").lower().split()
        )
        for control in (
            "$build-privilege-log",
            "$build-document-index",
            "$compute-procedural-deadlines",
            "never advise a recipient to ignore or refuse",
            "tipping-off",
        ):
            self.assertIn(control, text)


if __name__ == "__main__":
    unittest.main()
