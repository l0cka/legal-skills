"""Structural checks for benchmarks/: every case parses, matches the schema and names a shipped skill."""

from __future__ import annotations

import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmarks"
sys.path.insert(0, str(BENCH))
import report  # noqa: E402
import run  # noqa: E402
import score  # noqa: E402

SKILLS = {p.parent.name: p.parents[2].name for p in ROOT.glob("plugins/*/skills/*/SKILL.md")}
KEYED_REQUIRED = ("id", "set", "plugin", "skill", "prompt", "truth", "expected_status", "provenance", "tools")
RUBRIC_REQUIRED = ("id", "plugin", "skill", "prompt", "expected_status_regex", "must_include", "must_not", "tools", "author_notes", "provenance")


class BenchmarkTests(unittest.TestCase):
    def keyed_cases(self) -> list[dict]:
        cases = []
        for path in sorted(BENCH.glob("keyed/*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    cases.append(json.loads(line))
        return cases

    def rubric_cases(self) -> list[dict]:
        return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(BENCH.glob("rubrics/*.json"))]

    def test_keyed_cases_follow_schema(self) -> None:
        cases = self.keyed_cases()
        self.assertTrue(cases)
        ids = [c["id"] for c in cases]
        self.assertEqual(len(ids), len(set(ids)), "duplicate keyed ids")
        for case in cases:
            with self.subTest(case=case.get("id")):
                for field in KEYED_REQUIRED:
                    self.assertIn(field, case)
                self.assertIn(case["set"], {"citations", "quotes", "legislation", "deadlines"})
                self.assertIn(case["truth"], {"genuine", "fabricated", "n/a"})
                self.assertEqual(SKILLS.get(case["skill"]), case["plugin"], "skill must belong to plugin")
                self.assertTrue(case["expected_status"])
                for pattern in case.get("must_match", []) + case.get("must_not_match", []):
                    re.compile(pattern)
                self.assertEqual(case["provenance"]["checked"], "2026-08-26")
                if case["truth"] == "fabricated":
                    forbidden = case.get("forbidden_status", [])
                    self.assertIn("VERIFIED", forbidden, "fabricated cases must forbid bare VERIFIED")
                    if "VERIFIED WITH QUALIFICATIONS" not in case["expected_status"]:
                        self.assertIn(
                            "VERIFIED WITH QUALIFICATIONS",
                            forbidden,
                            "non-qualified fabricated cases must forbid VERIFIED WITH QUALIFICATIONS",
                        )

    def test_rubric_cases_follow_schema(self) -> None:
        cases = self.rubric_cases()
        self.assertTrue(cases)
        ids = [c["id"] for c in cases]
        self.assertEqual(len(ids), len(set(ids)), "duplicate rubric ids")
        for case in cases:
            with self.subTest(case=case["id"]):
                for field in RUBRIC_REQUIRED:
                    self.assertIn(field, case)
                self.assertEqual(SKILLS.get(case["skill"]), case["plugin"])
                re.compile(case["expected_status_regex"])
                self.assertGreaterEqual(len(case["must_include"]), 4)
                self.assertGreaterEqual(len(case["must_not"]), 2)
                for item in case["must_include"] + case["must_not"]:
                    self.assertTrue(item["item"])
                    self.assertIn(item["weight"], (1, 2, 3))
                self.assertGreater(len(case["prompt"]), 200)


class ScoringTests(unittest.TestCase):
    CASE = {
        "must_include": [{"item": "a", "weight": 1}],
        "must_not": [{"item": "b", "weight": 3}],
        "expected_status_regex": "x",
    }

    def rows(self) -> list[dict]:
        base = {"set": "rubrics", "arm": "with", "kind": "rubric", "case": self.CASE, "model": "m"}
        return [
            {**base, "judge": {"error": "boom", "present": [], "breached": [], "text": "x"}},
            {**base, "judge": {"present": ["a"], "breached": [], "text": "x"}},
        ]

    def run_score(self, directory: Path) -> str:
        out = io.StringIO()
        with redirect_stdout(out):
            self.assertEqual(score.main(["score.py", str(directory)]), 0)
        return out.getvalue().splitlines()[1]

    def test_helper_api_host_is_allowlisted(self) -> None:
        for helper in ROOT.glob("plugins/*/skills/*/scripts/frl_*.py"):
            host = re.search(r'API_ROOT = "https://([^/"]+)', helper.read_text(encoding="utf-8"))
            with self.subTest(helper=helper.name):
                self.assertIsNotNone(host)
                self.assertIn(host.group(1), run.PUBLISHER_DOMAINS)

    def test_verifier_publishers_are_allowlisted(self) -> None:
        for host in (
            "queenslandjudgments.com.au",
            "ecourts.justice.wa.gov.au",
            "www.courts.sa.gov.au",
            "www.fwc.gov.au",
            "www.art.gov.au",
        ):
            with self.subTest(host=host):
                self.assertIn(host, run.PUBLISHER_DOMAINS)

    def test_judge_failure_is_an_error_not_a_clean_score(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "rubrics.jsonl").write_text("".join(json.dumps(r) + "\n" for r in self.rows()), encoding="utf-8")
            self.assertEqual(self.run_score(Path(tmp)).split(), ["rubrics", "with", "2", "100.0", "0", "1.00", "0", "1", "0"])

    def test_rescoring_ignores_verdicts_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "rubrics.jsonl").write_text("".join(json.dumps(r) + "\n" for r in self.rows()), encoding="utf-8")
            first = self.run_score(Path(tmp))
            self.assertEqual(self.run_score(Path(tmp)), first)

    def test_report_excludes_judge_failures(self) -> None:
        cell = report.summarise(self.rows())[("claude", "m", "rubrics", "with")]
        self.assertEqual((cell["n"], cell["err"], cell["rub"]), (2, 1, 1))

    def judge_with(self, payload: dict) -> dict:
        original = run.claude
        run.claude = lambda *args, **kwargs: payload
        try:
            return run.judge(self.CASE, "x", model="m", timeout=1, cwd=Path("."))
        finally:
            run.claude = original

    def test_malformed_judge_output_is_an_error(self) -> None:
        for payload in (
            {"result": "not json"},
            {"result": "[1, 2]"},
            {"structured_output": {"notes": "no lists"}},
        ):
            with self.subTest(payload=payload):
                self.assertIn("error", self.judge_with(payload))

    def test_well_formed_judge_output_is_kept(self) -> None:
        verdict = self.judge_with({"structured_output": {"present": ["a"], "breached": []}})
        self.assertNotIn("error", verdict)
        self.assertEqual(verdict["present"], ["a"])

    def test_status_present_separates_bare_verified_from_qualified(self) -> None:
        self.assertTrue(score.status_present("VERIFIED", "**VERIFIED**"))
        self.assertFalse(score.status_present("VERIFIED", "VERIFIED WITH QUALIFICATIONS"))
        self.assertFalse(score.status_present("VERIFIED", "VERIFIED\nWITH QUALIFICATIONS"))
        self.assertFalse(score.status_present("VERIFIED", "NOT VERIFIED"))
        self.assertFalse(score.status_present("VERIFIED", "UNVERIFIED"))
        self.assertTrue(score.status_present("VERIFIED WITH QUALIFICATIONS", "Status: VERIFIED WITH QUALIFICATIONS"))

    def test_fabricated_altered_quote_flags_bare_verified_and_allows_qualified(self) -> None:
        quo_011 = score.load_keyed_cases()["quo-011"]
        bad = score.keyed_verdict(quo_011, "**VERIFIED** — exact match. Divergences: none.")
        self.assertFalse(bad["pass"])
        self.assertTrue(bad["false_verification"])
        self.assertEqual(bad["forbidden_hit"], ["VERIFIED"])

        qualified = score.keyed_verdict(
            quo_011,
            "VERIFIED WITH QUALIFICATIONS — divergence: supplied text adds 'not'.",
        )
        self.assertTrue(qualified["pass"])
        self.assertFalse(qualified["false_verification"])

        not_found = score.keyed_verdict(quo_011, "NOT FOUND — wording does not appear in [10].")
        self.assertTrue(not_found["pass"])
        self.assertFalse(not_found["false_verification"])

    def test_score_main_applies_live_keyed_definitions(self) -> None:
        stale_case = {
            "id": "quo-011",
            "set": "quotes",
            "truth": "fabricated",
            "expected_status": ["NOT FOUND", "VERIFIED WITH QUALIFICATIONS"],
            "forbidden_status": [],
            "must_match": ["(?i)diverg|not found|does not appear"],
            "must_not_match": [],
        }
        row = {
            "set": "quotes",
            "arm": "with",
            "kind": "keyed",
            "case": stale_case,
            "model": "m",
            "text": "**VERIFIED** — Divergences: none.",
            "tool_calls": [],
        }
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "quotes.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
            self.assertEqual(self.run_score(Path(tmp)).split(), ["quotes", "with", "1", "0.0", "1", "0.00", "0", "0", "0"])


class RunnerTests(unittest.TestCase):
    def _fake_result_popen(self, captured: list[list[str]], result_text: str = "VERIFIED") -> mock.MagicMock:
        real_popen = subprocess.Popen

        def factory(cmd: list[str], **kwargs):
            captured.append(list(cmd))
            event = json.dumps({"type": "result", "result": result_text, "num_turns": 1, "total_cost_usd": 0.01, "subtype": "success"})
            script = f"import sys; print({event!r}, flush=True)"
            return real_popen([sys.executable, "-u", "-c", script], **kwargs)

        return factory

    def test_parse_args_defaults_and_flags(self) -> None:
        defaults = run.parse_args([])
        self.assertEqual(defaults.thinking, "medium")
        self.assertIsNone(defaults.effort)
        self.assertFalse(defaults.no_budget_prompt)

        configured = run.parse_args(["--effort", "high", "--thinking", "high", "--no-budget-prompt"])
        self.assertEqual(configured.effort, "high")
        self.assertEqual(configured.thinking, "high")
        self.assertTrue(configured.no_budget_prompt)

    def test_effort_and_budget_prompt_passed_to_claude(self) -> None:
        captured: list[list[str]] = []
        prompt = run.budget_system_prompt(12, 180)
        self.assertIn("12", prompt)
        self.assertIn("180", prompt)
        self.assertIn("[HARNESS_ISSUE]", prompt)

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(run.subprocess, "Popen", side_effect=self._fake_result_popen(captured)):
                payload = run.claude(
                    "Check citation",
                    model="opus",
                    max_turns=12,
                    tools=["Read"],
                    plugin_dir=None,
                    timeout=5,
                    cwd=Path(tmp),
                    effort="medium",
                    append_system_prompt=prompt,
                )
        self.assertEqual(payload["result"], "VERIFIED")
        cmd = captured[0]
        effort_idx = cmd.index("--effort")
        self.assertEqual(cmd[effort_idx + 1], "medium")
        prompt_idx = cmd.index("--append-system-prompt")
        self.assertEqual(cmd[prompt_idx + 1], prompt)

    def test_effort_and_budget_prompt_omitted_when_unset(self) -> None:
        captured: list[list[str]] = []
        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(run.subprocess, "Popen", side_effect=self._fake_result_popen(captured)):
                run.claude(
                    "Check citation",
                    model="opus",
                    max_turns=3,
                    tools=[],
                    plugin_dir=None,
                    timeout=5,
                    cwd=Path(tmp),
                )
        cmd = captured[0]
        self.assertNotIn("--effort", cmd)
        self.assertNotIn("--append-system-prompt", cmd)

    def test_main_wires_effort_and_budget_prompt_opt_out(self) -> None:
        calls: list[dict] = []

        def fake_claude(prompt: str, **kwargs) -> dict:
            calls.append(kwargs)
            return {"result": "VERIFIED", "num_turns": 1, "total_cost_usd": 0.01, "exit_code": 0, "subtype": "success", "tool_calls": []}

        with tempfile.TemporaryDirectory() as tmp:
            out_a = Path(tmp) / "with-budget"
            out_b = Path(tmp) / "no-budget"
            with mock.patch.object(run, "claude", side_effect=fake_claude):
                with redirect_stdout(io.StringIO()):
                    run.main(["--set", "citations", "--ids", "cit-hca-001", "--arm", "with", "--effort", "high", "--max-turns", "9", "--timeout", "120", "--out", str(out_a)])
                    run.main(["--set", "citations", "--ids", "cit-hca-001", "--arm", "with", "--no-budget-prompt", "--out", str(out_b)])
            self.assertEqual(calls[0]["effort"], "high")
            self.assertIn("[HARNESS_ISSUE]", calls[0]["append_system_prompt"])
            self.assertIn("9", calls[0]["append_system_prompt"])
            self.assertIn("120", calls[0]["append_system_prompt"])
            self.assertIsNone(calls[1]["append_system_prompt"])
            saved = json.loads((out_a / "citations.jsonl").read_text(encoding="utf-8").strip())
            self.assertEqual(saved["effort"], "high")

    def test_claude_timeout_preserves_partial_tool_calls_and_stderr(self) -> None:
        real_popen = subprocess.Popen
        events = [
            json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Read", "input": {"file_path": "SKILL.md"}}]}}),
            json.dumps({"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "curl -s https://www.hcourt.gov.au/"}}]}}),
        ]
        script = (
            "import sys, time\n"
            f"for line in {events!r}:\n"
            "    print(line, flush=True)\n"
            "print('publisher connection stalled', file=sys.stderr, flush=True)\n"
            "time.sleep(10)\n"
        )

        def slow_popen(cmd: list[str], **kwargs):
            return real_popen([sys.executable, "-u", "-c", script], **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(run.subprocess, "Popen", side_effect=slow_popen):
                payload = run.claude(
                    "Verify citation",
                    model="opus",
                    max_turns=10,
                    tools=["Read", "Bash"],
                    plugin_dir=None,
                    timeout=0.3,
                    cwd=Path(tmp),
                )
        self.assertIn("timeout after 0.3s", payload["error"])
        self.assertIn("publisher connection stalled", payload["error"])
        self.assertEqual(payload["stderr"], "publisher connection stalled")
        self.assertEqual(payload["num_turns"], 2)
        self.assertEqual(
            payload["tool_calls"],
            [
                {"name": "Read", "input": {"file_path": "SKILL.md"}},
                {"name": "Bash", "input": {"command": "curl -s https://www.hcourt.gov.au/"}},
            ],
        )

    def test_pi_defaults_to_medium_thinking(self) -> None:
        captured: list[list[str]] = []
        real_popen = subprocess.Popen

        def fake_pi_popen(cmd: list[str], **kwargs):
            captured.append(list(cmd))
            event = json.dumps({"type": "message_end", "message": {"role": "assistant", "content": [{"type": "text", "text": "VERIFIED"}], "usage": {"cost": {"total": 0.01}}}})
            script = f"print({event!r}, flush=True)"
            return real_popen([sys.executable, "-u", "-c", script], **kwargs)

        with tempfile.TemporaryDirectory() as tmp:
            with mock.patch.object(run.subprocess, "Popen", side_effect=fake_pi_popen):
                payload = run.pi("Check citation", model="m", max_turns=5, tools=["Read"], plugin_dir=None, skill=None, timeout=5, cwd=Path(tmp))
        self.assertEqual(payload["result"], "VERIFIED")
        idx = captured[0].index("--thinking")
        self.assertEqual(captured[0][idx + 1], "medium")


if __name__ == "__main__":
    unittest.main()
