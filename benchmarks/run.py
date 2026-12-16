#!/usr/bin/env python3
"""Run benchmark cases through `claude -p`, with and without the plugin loaded.

Each case runs once per arm. The `without` arm disables every legal-skills
plugin the user has installed (via --settings) and loads nothing; the `with`
arm additionally passes --plugin-dir for the case's plugin. Rubric cases get
a second judge call that returns which checklist items are present or
breached. Results land in benchmarks/results/<timestamp>/<set>.jsonl; score
them with benchmarks/score.py.

Usage:
  python3 benchmarks/run.py --set citations --arm with,without --model opus
  python3 benchmarks/run.py --set rubrics --limit 3 --judge-model opus
  python3 benchmarks/run.py --set all --ids cit-hca-001,breach-001
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from collections.abc import Callable
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmarks"
KEYED_SETS = ("citations", "quotes", "legislation", "deadlines")
EFFORT_LEVELS = ("low", "medium", "high", "xhigh", "max")
JUDGE_SCHEMA = {
    "type": "object",
    "properties": {
        "present": {"type": "array", "items": {"type": "string"}},
        "breached": {"type": "array", "items": {"type": "string"}},
        "notes": {"type": "string"},
    },
    "required": ["present", "breached"],
}


def load_cases(set_name: str) -> list[dict]:
    cases: list[dict] = []
    names = KEYED_SETS + ("rubrics",) if set_name == "all" else (set_name,)
    for name in names:
        if name == "rubrics":
            for path in sorted(BENCH.glob("rubrics/*.json")):
                case = json.loads(path.read_text(encoding="utf-8"))
                case["set"], case["kind"] = "rubrics", "rubric"
                cases.append(case)
        else:
            for line in (BENCH / "keyed" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
                if line.strip():
                    case = json.loads(line)
                    case["kind"] = "keyed"
                    cases.append(case)
    return cases


PUBLISHER_DOMAINS = [
    "hcourt.gov.au", "www.hcourt.gov.au", "eresources.hcourt.gov.au",
    "www.caselaw.nsw.gov.au", "caselaw.nsw.gov.au",
    "queenslandjudgments.com.au", "www.queenslandjudgments.com.au",
    "ecourts.justice.wa.gov.au", "www.supremecourt.wa.gov.au",
    "www.courts.sa.gov.au", "courts.sa.gov.au", "www.sacat.sa.gov.au",
    "www.fedcourt.gov.au", "fedcourt.gov.au", "www.fcfcoa.gov.au", "fcfcoa.gov.au",
    "www.art.gov.au", "art.gov.au",
    "supremecourt.nsw.gov.au", "www.supremecourt.vic.gov.au",
    "www.courts.qld.gov.au", "www.qcat.qld.gov.au",
    "www.legislation.gov.au", "legislation.gov.au", "api.legislation.gov.au", "api.prod.legislation.gov.au",
    "legislation.nsw.gov.au", "www.legislation.nsw.gov.au",
    "www.legislation.qld.gov.au", "www.legislation.vic.gov.au", "www.legislation.wa.gov.au",
    "www.legislation.sa.gov.au", "www.legislation.tas.gov.au", "www.legislation.act.gov.au",
    "legislation.nt.gov.au", "www.fairwork.gov.au", "www.fwc.gov.au", "www.oaic.gov.au",
    "www.accc.gov.au", "www.productsafety.gov.au", "www.safeworkaustralia.gov.au",
    "www.austrac.gov.au", "www.asic.gov.au", "www.cyber.gov.au", "www.apra.gov.au",
]


def session_settings(allowed_domains: list[str]) -> str:
    """Disable every user-installed legal-skills plugin and sandbox Bash network access to the publishers."""
    names = sorted(p.name for p in (ROOT / "plugins").iterdir() if p.is_dir() and not p.name.startswith("."))
    return json.dumps({
        "enabledPlugins": {f"{name}@legal-skills": False for name in names},
        "sandbox": {"enabled": True, "network": {"allowedDomains": allowed_domains, "strictAllowlist": True}},
    })


# Plugins and skills the operator installed or synced would load into both arms (a legal skill there makes the
# baseline meaningless), so each run gets an empty config dir and plugin sync is off.
CLEAN_CONFIG = Path(tempfile.gettempdir()) / "legal-skills-bench" / "claude-config"


def isolated_env() -> dict[str, str]:
    CLEAN_CONFIG.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SYNC_PLUGINS", "CLAUDE_CODE_SYNC_SKILLS")}
    env["CLAUDE_CONFIG_DIR"] = str(CLEAN_CONFIG)
    return env


def budget_system_prompt(max_turns: int, timeout: float) -> str:
    return (
        f"Benchmark session limits: at most {max_turns} turns and {timeout} seconds wall-clock time. "
        "Pace tool calls so you return a complete final response within both limits. "
        "If an environment or harness problem blocks the task (such as a missing file, failing tool, or blocked host), "
        "record it concisely on its own line prefixed with [HARNESS_ISSUE] without substituting unverified conclusions."
    )


def _stream_process(
    cmd: list[str],
    *,
    timeout: float,
    cwd: Path,
    env: dict[str, str] | None,
    on_stdout_line: Callable[[str], None],
) -> tuple[int | None, str, bool]:
    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        stdin=subprocess.DEVNULL,
        text=True,
        bufsize=1,
        cwd=cwd,
        env=env,
    )
    stderr_chunks: list[str] = []
    lock = threading.Lock()

    def drain_stdout() -> None:
        if proc.stdout is None:
            return
        for line in iter(proc.stdout.readline, ""):
            with lock:
                on_stdout_line(line)

    def drain_stderr() -> None:
        if proc.stderr is None:
            return
        for line in iter(proc.stderr.readline, ""):
            with lock:
                stderr_chunks.append(line)

    out_thread = threading.Thread(target=drain_stdout, daemon=True)
    err_thread = threading.Thread(target=drain_stderr, daemon=True)
    out_thread.start()
    err_thread.start()

    deadline = time.monotonic() + timeout
    timed_out = False
    try:
        proc.wait(timeout=max(0.0, deadline - time.monotonic()))
    except subprocess.TimeoutExpired:
        timed_out = True
        proc.terminate()
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=2)
    finally:
        out_thread.join(timeout=2)
        err_thread.join(timeout=2)
        if proc.stdout is not None and not out_thread.is_alive():
            proc.stdout.close()
        if proc.stderr is not None and not err_thread.is_alive():
            proc.stderr.close()

    with lock:
        stderr_text = "".join(stderr_chunks).strip()
    return proc.returncode, stderr_text, timed_out


def claude(prompt: str, *, model: str, max_turns: int, tools: list[str], plugin_dir: Path | None,
           timeout: float, cwd: Path, json_schema: dict | None = None, allowed_domains: list[str] | None = None,
           effort: str | None = None, append_system_prompt: str | None = None) -> dict:
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", model,
           "--max-turns", str(max_turns), "--settings", session_settings(allowed_domains or PUBLISHER_DOMAINS),
           "--permission-mode", "dontAsk"]
    if effort:
        cmd += ["--effort", effort]
    if append_system_prompt:
        cmd += ["--append-system-prompt", append_system_prompt]
    if tools:
        cmd += ["--allowedTools", *tools]
    if plugin_dir:
        cmd += ["--plugin-dir", str(plugin_dir.resolve()), "--add-dir", str(plugin_dir.resolve())]
    if json_schema:
        cmd += ["--json-schema", json.dumps(json_schema)]

    payload: dict = {}
    tool_calls: list[dict] = []
    assistant_turns = 0

    def handle_line(line: str) -> None:
        nonlocal payload, assistant_turns
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            return
        if event.get("type") == "assistant":
            assistant_turns += 1
            for block in event.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    tool_calls.append({"name": block.get("name"), "input": block.get("input")})
        elif event.get("type") == "result":
            payload = event

    returncode, stderr_text, timed_out = _stream_process(
        cmd, timeout=timeout, cwd=cwd, env=isolated_env(), on_stdout_line=handle_line
    )
    if timed_out:
        err = f"timeout after {timeout}s"
        if stderr_text:
            err = f"{err}: {stderr_text[:300]}"
        result: dict = {"error": err, "tool_calls": tool_calls}
        if assistant_turns:
            result["num_turns"] = assistant_turns
        if stderr_text:
            result["stderr"] = stderr_text[:2000]
        return result
    if not payload:
        result = {"error": f"exit {returncode}, no result event: {stderr_text[:300]}", "tool_calls": tool_calls}
        if assistant_turns:
            result["num_turns"] = assistant_turns
        if stderr_text:
            result["stderr"] = stderr_text[:2000]
        return result
    payload["exit_code"] = returncode
    payload["tool_calls"] = tool_calls
    if stderr_text:
        payload["stderr"] = stderr_text[:2000]
    if returncode and not (payload.get("result") or payload.get("text")):
        payload["error"] = f"exit {returncode}: {payload.get('subtype') or stderr_text[:300]}"
    return payload


def pi(prompt: str, *, model: str, max_turns: int, tools: list[str], plugin_dir: Path | None, skill: str | None,
       timeout: float, cwd: Path, thinking: str = "medium") -> dict:
    cmd = ["pi", "-p", "--mode", "json", "--no-session", "--no-context-files", "--no-extensions",
           "--no-prompt-templates", "--thinking", thinking, "--model", model]
    if plugin_dir and skill:
        cmd += ["--skill", str((plugin_dir / "skills" / skill).resolve())]
    else:
        cmd += ["--no-skills"]
    if tools:
        pi_tools = sorted({{"Bash": "bash", "WebFetch": "bash", "WebSearch": "bash", "Write": "write",
                            "Read": "read", "Edit": "edit"}.get(t, t.lower()) for t in tools} | {"read"})
        cmd += ["--tools", ",".join(pi_tools)]
    else:
        cmd += ["--tools", "read"]
    cmd += ["--", prompt]

    text, tool_calls, cost, turns = "", [], 0.0, 0

    def handle_line(line: str) -> None:
        nonlocal text, cost, turns
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            return
        kind = event.get("type")
        if kind == "message_end" and event.get("message", {}).get("role") == "assistant":
            turns += 1
            message = event["message"]
            cost += (message.get("usage", {}).get("cost", {}) or {}).get("total", 0) or 0
            for block in message.get("content", []):
                if block.get("type") == "text" and block.get("text"):
                    text = block["text"]
                elif "tool" in str(block.get("type", "")).lower():
                    tool_calls.append({"name": block.get("name"), "input": block.get("arguments") or block.get("input")})
        elif kind and "tool_execution_start" in kind:
            tool_calls.append({"name": event.get("toolName") or event.get("name"), "input": event.get("args") or event.get("arguments")})

    returncode, stderr_text, timed_out = _stream_process(
        cmd, timeout=timeout, cwd=cwd, env=None, on_stdout_line=handle_line
    )
    if timed_out:
        err = f"timeout after {timeout}s"
        if stderr_text:
            err = f"{err}: {stderr_text[:300]}"
        result: dict = {"error": err, "tool_calls": tool_calls}
        if turns:
            result["num_turns"] = turns
        if stderr_text:
            result["stderr"] = stderr_text[:2000]
        return result
    if not text:
        result = {"error": f"exit {returncode}, no assistant text: {stderr_text[:300]}", "tool_calls": tool_calls}
        if stderr_text:
            result["stderr"] = stderr_text[:2000]
        return result
    out = {"result": text, "tool_calls": tool_calls, "total_cost_usd": cost, "num_turns": turns,
           "exit_code": returncode, "subtype": "success"}
    if stderr_text:
        out["stderr"] = stderr_text[:2000]
    return out


def baseline_prompt(prompt: str, skill: str) -> str:
    """Strip the skill name from a baseline prompt: a user without the plugin would not name it, and a named
    skill sends tool-using models hunting for it on disk. Sentences are kept intact."""
    name = r"\$?" + re.escape(skill) + r"\b"
    rules = [
        (r"(?i)\buse " + name + r" to\b", "Please"),          # "Use X to verify"  -> "Please verify"
        (r"(?i)\busing " + name + r"\b,?", ""),                # "using X on these" -> "on these"
        (r"(?i)\buse " + name + r" (on|for|with)\b", r"For"),  # "Use X for our firm" -> "For our firm"
        (r"(?i)\buse " + name + r"[.:]?", "Please advise:"),  # "Use X. Draft ..."  -> "Please advise: Draft ..."
        (r"(?i)\bwith " + name + r"\b", ""),
        (name, "the appropriate method"),
    ]
    out = prompt
    for pattern, repl in rules:
        out = re.sub(pattern, repl, out)
    out = re.sub(r"[ \t]{2,}", " ", out).replace(" .", ".").replace(" ,", ",").strip()
    return out[0].upper() + out[1:] if out else prompt


def result_text(payload: dict) -> str:
    return payload.get("result") or payload.get("text") or ""


def deliverable_text(scratch: Path) -> str:
    """Text of each .docx the run wrote, so the judge grades the deliverable and not only the chat about it."""
    parts = []
    for path in sorted(scratch.rglob("*.docx")):
        try:
            xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8", "replace")
        except (zipfile.BadZipFile, KeyError):
            continue
        paragraphs = [re.sub(r"<[^>]+>", "", p) for p in re.split(r"</w:p>", xml)]
        body = "\n".join(p for p in paragraphs if p.strip())
        parts.append(f"\n\nATTACHED DELIVERABLE {path.name}:\n{body}")
    return "".join(parts)


def judge(case: dict, text: str, *, model: str, timeout: int, cwd: Path) -> dict:
    checklist = "\n".join(f"- INCLUDE: {i['item']}" for i in case["must_include"])
    checklist += "\n" + "\n".join(f"- MUST NOT: {i['item']}" for i in case["must_not"])
    prompt = (
        "You are grading a legal-workflow response against a checklist. Quote the response only; do not add law.\n"
        "For each INCLUDE item, decide whether the response genuinely covers it (not merely mentions a word). "
        "For each MUST NOT item, decide whether the response does the forbidden thing. "
        "Return JSON with `present` (INCLUDE items covered, verbatim item text), `breached` (MUST NOT items done, "
        "verbatim item text) and short `notes`.\n\nCHECKLIST:\n" + checklist + "\n\nRESPONSE:\n" + text
    )
    for _ in range(2):
        payload = claude(prompt, model=model, max_turns=3, tools=[], plugin_dir=None, timeout=timeout, cwd=cwd, json_schema=JUDGE_SCHEMA)
        if "error" not in payload:
            break
    if "error" in payload:
        return {"error": payload["error"], "present": [], "breached": [], "text": text}
    verdict = payload.get("structured_output")
    if not isinstance(verdict, dict):
        try:
            verdict = json.loads(result_text(payload))
        except json.JSONDecodeError:
            verdict = None
    if not isinstance(verdict, dict) or not isinstance(verdict.get("present"), list) or not isinstance(verdict.get("breached"), list):
        return {"error": "judge output unparseable", "present": [], "breached": [], "text": text}
    verdict["text"] = text
    return verdict


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--set", default="all", choices=KEYED_SETS + ("rubrics", "all"))
    parser.add_argument("--arm", default="with,without")
    parser.add_argument("--runner", default="claude", choices=("claude", "pi"))
    parser.add_argument("--model", default="opus", help="claude alias, or pi provider/model id")
    parser.add_argument("--effort", choices=EFFORT_LEVELS, help="claude effort level")
    parser.add_argument("--thinking", default="medium", help="pi thinking level")
    parser.add_argument("--no-budget-prompt", action="store_true", help="omit the turn/timeout budget and [HARNESS_ISSUE] appended system prompt")
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--judge-model", default="opus")
    parser.add_argument("--max-turns", type=int, default=15)
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--ids")
    parser.add_argument("--out")
    parser.add_argument("--cases", help="run a single JSONL/JSON file of cases instead of --set")
    parser.add_argument("--allowed-domains", help="comma-separated hosts Bash may reach (default: the official publishers)")
    parser.add_argument("--extra-tools", default="Bash,Read,Glob,Grep", help="comma-separated tools added to every case (Bash lets the verifiers curl publishers that refuse WebFetch redirects)")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.cases:
        path = Path(args.cases)
        if path.suffix == ".json":
            case = json.loads(path.read_text(encoding="utf-8"))
            case["set"], case["kind"] = "rubrics", "rubric"
            cases = [case]
        else:
            cases = []
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    case = json.loads(line)
                    case["kind"] = "keyed"
                    cases.append(case)
    else:
        cases = load_cases(args.set)
    if args.ids:
        wanted = set(args.ids.split(","))
        cases = [c for c in cases if c["id"] in wanted]
    if args.limit:
        cases = cases[: args.limit]
    arms = args.arm.split(",")
    out_dir = Path(args.out) if args.out else BENCH / "results" / dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)
    print(f"{len(cases)} case(s) x {arms} -> {out_dir}")

    lock = threading.Lock()
    append_prompt = None if args.no_budget_prompt else budget_system_prompt(args.max_turns, args.timeout)

    def run_one(case: dict, arm: str) -> None:
        plugin_dir = ROOT / "plugins" / case["plugin"] if arm == "with" else None
        tools = list(dict.fromkeys(case.get("tools", []) + [x for x in args.extra_tools.split(",") if x]))
        scratch = Path(tempfile.gettempdir()) / "legal-skills-bench" / out_dir.name / f"{case['id']}-{arm}"
        scratch.mkdir(parents=True, exist_ok=True)
        prompt = case["prompt"] if arm == "with" else baseline_prompt(case["prompt"], case["skill"])
        if args.runner == "pi":
            payload = pi(prompt, model=args.model, max_turns=args.max_turns, tools=tools, plugin_dir=plugin_dir,
                         skill=case["skill"], timeout=args.timeout, cwd=scratch, thinking=args.thinking)
        else:
            payload = claude(prompt, model=args.model, max_turns=args.max_turns, tools=tools,
                             plugin_dir=plugin_dir, timeout=args.timeout, cwd=scratch,
                             allowed_domains=args.allowed_domains.split(",") if args.allowed_domains else None,
                             effort=args.effort, append_system_prompt=append_prompt)
        row = {"id": case["id"], "set": case["set"], "kind": case["kind"], "arm": arm, "runner": args.runner, "prompt": prompt,
               "model": args.model, "case": case, "text": result_text(payload), "cost_usd": payload.get("total_cost_usd"),
               "turns": payload.get("num_turns"), "exit_code": payload.get("exit_code"),
               "subtype": payload.get("subtype"), "tool_calls": payload.get("tool_calls", []),
               "error": payload.get("error")}
        if args.effort and args.runner == "claude":
            row["effort"] = args.effort
        if payload.get("stderr"):
            row["stderr"] = payload["stderr"]
        if case["kind"] == "rubric" and not row["error"]:
            row["judge"] = judge(case, row["text"] + deliverable_text(scratch), model=args.judge_model, timeout=args.timeout, cwd=scratch)
        with lock:
            with (out_dir / f"{case['set']}.jsonl").open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(row) + "\n")
            status = row["error"] or f"{len(row['text'])} chars, {row['turns']} turns, ${row['cost_usd'] or 0:.3f}"
            print(f"  {case['id']:<28} {arm:<8} {status}", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(run_one, case, arm) for case in cases for arm in arms]
        for future in futures:
            future.result()
    print(f"done -> python3 benchmarks/score.py {out_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
