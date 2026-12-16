from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_currency", ROOT / "scripts" / "check_currency.py")
assert SPEC and SPEC.loader
check_currency = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = check_currency
SPEC.loader.exec_module(check_currency)


class CheckCurrencyTests(unittest.TestCase):
    def test_report_covers_all_areas_watch_registers_and_protocols(self) -> None:
        report = check_currency.build_report(ROOT, today=dt.date(2026, 12, 4), stale_days=30, live_frl=False)
        self.assertEqual(report["as_at"], "2026-12-04")
        self.assertEqual(len(report["areas"]), 17)
        self.assertGreater(len(report["watch_items"]), 0)
        self.assertGreater(len(report["pending_deadline_entries"]), 0)
        self.assertEqual(report["live_frl_checks"], [])

    def test_area_expiry_thresholds_flag_due_soon_and_expired(self) -> None:
        due_report = check_currency.build_report(ROOT, today=dt.date(2027, 2, 1), stale_days=30)
        statuses = {a["id"]: a["status"] for a in due_report["areas"]}
        self.assertEqual(statuses["aml-ctf"], "due_soon")
        expired_report = check_currency.build_report(ROOT, today=dt.date(2027, 3, 1), stale_days=30)
        expired_statuses = {a["id"]: a["status"] for a in expired_report["areas"]}
        self.assertEqual(expired_statuses["aml-ctf"], "expired")

    def test_markdown_and_json_render_cleanly(self) -> None:
        report = check_currency.build_report(ROOT, today=dt.date(2026, 12, 4), stale_days=10)
        md = check_currency.render_markdown(report)
        self.assertIn("# Currency Check Report (2026-12-04)", md)
        self.assertIn("## Practice area `lawCheckedOn` status", md)
        self.assertIn("## Court AI protocol register", md)
        self.assertIn("## Pending procedural deadline entries", md)
        parsed = json.loads(json.dumps(report))
        self.assertEqual(parsed["as_at"], "2026-12-04")

    def test_live_frl_mode_detects_compilation_change(self) -> None:
        fake_frl = mock.Mock()
        fake_frl.check.return_value = {
            "title": {"status": "InForce"},
            "version": {"registerId": "C2099C99999"},
        }
        with mock.patch.object(check_currency, "load_frl_lookup", return_value=fake_frl):
            rows = check_currency.live_frl_checks(ROOT, dt.date(2026, 12, 4))
        self.assertEqual(len(rows), len(check_currency.TRACKED_COMMONWEALTH_TITLES))
        cca = next(r for r in rows if r["titleId"] == "C2004A00109")
        self.assertTrue(cca["changed"])
        self.assertEqual(cca["liveRegisterId"], "C2099C99999")
        self.assertEqual(cca["latestRegisteredCompilation"], "C2099C99999")
        self.assertFalse(cca["uncompiled"])

    def test_live_frl_uncompiled_version_surfaces_status_and_latest_compilation(self) -> None:
        fake_frl = mock.Mock()

        def fake_check(tid: str, as_at: str) -> dict:
            if tid == "C2004A03712":
                return {
                    "title": {
                        "status": "InForce",
                        "hasCommencedUnincorporatedAmendments": True,
                    },
                    "version": {
                        "registerId": None,
                        "isCurrent": True,
                        "isLatest": False,
                        "start": "2026-12-10",
                        "hasUnincorporatedAmendments": True,
                    },
                    "currencyFlags": {
                        "currentTitleHasCommencedUnincorporatedAmendments": True,
                        "versionHasUnincorporatedAmendments": True,
                    },
                }
            return {
                "title": {"status": "InForce", "hasCommencedUnincorporatedAmendments": False},
                "version": {"registerId": "C2026C00405"},
            }

        fake_frl.check.side_effect = fake_check
        fake_frl.title_url.side_effect = lambda tid: f"https://api.prod.legislation.gov.au/v1/Titles('{tid}')"
        fake_frl.api_get.return_value = {
            "id": "C2004A03712",
            "versions": [
                {"registerId": "C2025C00100", "isLatest": False, "isCurrent": False, "start": "2025-01-01"},
                {"registerId": "C2026C00227", "isLatest": True, "isCurrent": False, "start": "2026-06-04"},
                {"registerId": None, "isLatest": False, "isCurrent": True, "start": "2026-12-10"},
            ],
        }
        with mock.patch.object(check_currency, "load_frl_lookup", return_value=fake_frl):
            rows = check_currency.live_frl_checks(ROOT, dt.date(2026, 12, 16))
        privacy = next(r for r in rows if r["titleId"] == "C2004A03712")
        self.assertIsNone(privacy["liveRegisterId"])
        self.assertTrue(privacy["uncompiled"])
        self.assertTrue(privacy["hasCommencedUnincorporatedAmendments"])
        self.assertEqual(privacy["latestRegisteredCompilation"], "C2026C00227")
        self.assertTrue(privacy["changed"])
        self.assertIsNone(privacy["error"])

        report = check_currency.build_report(ROOT, today=dt.date(2026, 12, 16), live_frl=False)
        report["live_frl_checks"] = [privacy]
        md = check_currency.render_markdown(report)
        frl_section = md.split("## Live Federal Register of Legislation checks", 1)[1]
        self.assertIn(
            "uncompiled (hasCommencedUnincorporatedAmendments); latest registered: C2026C00227",
            frl_section,
        )
        self.assertNotIn("| n/a |", frl_section)

    def test_live_frl_uncompiled_falls_back_to_latest_start_when_is_latest_absent(self) -> None:
        fake_frl = mock.Mock()
        fake_frl.check.return_value = {
            "title": {"status": "InForce", "hasCommencedUnincorporatedAmendments": False},
            "version": {"registerId": None, "start": "2026-12-04"},
            "versions": [
                {"registerId": "C2025C00010", "start": "2025-03-01"},
                {"registerId": "C2026C00405", "start": "2026-07-01"},
                {"registerId": None, "start": "2026-12-04"},
            ],
        }
        with mock.patch.object(check_currency, "load_frl_lookup", return_value=fake_frl):
            rows = check_currency.live_frl_checks(ROOT, dt.date(2026, 12, 16))
        corps = next(r for r in rows if r["titleId"] == "C2004A00818")
        self.assertTrue(corps["uncompiled"])
        self.assertFalse(corps["hasCommencedUnincorporatedAmendments"])
        self.assertEqual(corps["latestRegisteredCompilation"], "C2026C00405")
        self.assertEqual(
            check_currency.format_live_frl_cell(corps),
            "uncompiled; latest registered: C2026C00405",
        )

    def test_live_frl_error_row_renders_na(self) -> None:
        fake_frl = mock.Mock()
        fake_frl.check.side_effect = RuntimeError("HTTP 503")
        with mock.patch.object(check_currency, "load_frl_lookup", return_value=fake_frl):
            rows = check_currency.live_frl_checks(ROOT, dt.date(2026, 12, 16))
        row = rows[0]
        self.assertEqual(row["error"], "HTTP 503")
        self.assertFalse(row["uncompiled"])
        self.assertEqual(check_currency.format_live_frl_cell(row), "n/a")


if __name__ == "__main__":
    unittest.main()
