#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "legal-skills"
LAW_CHECK_MAX_AGE_DAYS = 183
LAW_CHECK_WARNING_DAYS = 30
READ_AT_SOURCE = "read at the official source"
TITLE_ID_PATTERN = re.compile(r"https://www\.legislation\.gov\.au/([CF]\d{4}[ALBC]\d{5})/")
COMPILATION_PATTERN = re.compile(r"\b([CF]\d{4}C\d{5})\b")

TRACKED_COMMONWEALTH_TITLES: dict[str, str] = {
    "C2004A00109": "Competition and Consumer Act 2010",
    "C2004A03712": "Privacy Act 1988",
    "C2004A00818": "Corporations Act 2001",
    "C2009A00028": "Fair Work Act 2009",
    "C2006A00169": "Anti-Money Laundering and Counter-Terrorism Financing Act 2006",
    "C1901A00002": "Acts Interpretation Act 1901",
    "C2004A01224": "Legislation Act 2003",
    "F2011L01551": "Federal Court Rules 2011",
    "F2025L01026": "AML/CTF Rules 2025",
    "F2026L00393": "AML/CTF Transitional Rules 2026",
    "F2025L00753": "Competition and Consumer (Notification of Acquisitions) Determination 2025",
}


def load_frl_lookup(root: Path = ROOT) -> Any:
    path = root / "plugins" / "legal-skills" / "skills" / "check-commonwealth-legislation" / "scripts" / "frl_lookup.py"
    spec = importlib.util.spec_from_file_location("frl_lookup", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def area_currency(root: Path, today: dt.date) -> list[dict[str, Any]]:
    catalog = json.loads((root / "plugins" / "legal-skills" / "catalog.json").read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    for area in catalog["areas"]:
        checked = dt.date.fromisoformat(area["lawCheckedOn"])
        age = (today - checked).days
        remaining = LAW_CHECK_MAX_AGE_DAYS - age
        if remaining < 0:
            status = "expired"
        elif remaining <= LAW_CHECK_WARNING_DAYS:
            status = "due_soon"
        else:
            status = "ok"
        rows.append(
            {
                "id": area["id"],
                "displayName": area["displayName"],
                "skillCount": len(area["skills"]),
                "lawCheckedOn": area["lawCheckedOn"],
                "ageDays": age,
                "daysRemaining": remaining,
                "status": status,
            }
        )
    rows.sort(key=lambda item: (item["daysRemaining"], item["id"]))
    return rows


def watch_register_items(root: Path, today: dt.date, stale_days: int) -> list[dict[str, Any]]:
    plugin = root / "plugins" / "legal-skills"
    rows: list[dict[str, Any]] = []
    for path in sorted(plugin.glob("skills/*/references/watch-register.json")):
        skill = path.parents[1].name
        register = json.loads(path.read_text(encoding="utf-8"))
        for item in register.get("watch_items", []):
            reviewed_on = item.get("reviewed_on")
            if reviewed_on:
                days_since = (today - dt.date.fromisoformat(reviewed_on)).days
                stale = days_since > stale_days
            else:
                days_since = None
                stale = True
            rows.append(
                {
                    "skill": skill,
                    "id": item["id"],
                    "item": item["item"],
                    "reviewed_on": reviewed_on,
                    "days_since_review": days_since,
                    "stale": stale,
                    "primary_sources": list(item.get("primary_sources", [])),
                }
            )
    return rows


def unread_court_ai_protocols(root: Path) -> dict[str, Any]:
    path = (
        root
        / "plugins"
        / "legal-skills"
        / "skills"
        / "check-court-ai-protocol"
        / "references"
        / "court-ai-protocol-register.json"
    )
    register = json.loads(path.read_text(encoding="utf-8"))
    unread = [
        {
            "id": item["id"],
            "forum": item["forum"],
            "jurisdiction": item["jurisdiction"],
            "evidence_state": item["evidence_state"],
            "official_source": item["official_source"],
        }
        for item in register.get("instruments", [])
        if item.get("evidence_state") != READ_AT_SOURCE
    ]
    return {
        "as_at": register.get("as_at"),
        "unread": unread,
        "no_entry_at_snapshot": list(register.get("no_entry_at_snapshot", [])),
    }


def pending_deadline_entries(root: Path) -> list[dict[str, Any]]:
    rules_dir = root / "plugins" / "legal-skills" / "references" / "computation-rules"
    pending: list[dict[str, Any]] = []
    for path in sorted(rules_dir.glob("*.json")):
        table = json.loads(path.read_text(encoding="utf-8"))
        for kind in ("computation_provisions", "period_rules"):
            for entry in table.get(kind, []):
                evidence = entry.get("evidence", {})
                if evidence.get("state") != "verified":
                    pending.append(
                        {
                            "table": path.name,
                            "kind": kind,
                            "id": entry["id"],
                            "citation": entry.get("citation", ""),
                            "state": evidence.get("state", "unknown"),
                            "note": evidence.get("note", ""),
                        }
                    )
    return pending


def recorded_compilations(root: Path) -> dict[str, list[str]]:
    plugin = root / "plugins" / "legal-skills"
    found: dict[str, set[str]] = {tid: set() for tid in TRACKED_COMMONWEALTH_TITLES}
    for path in sorted(plugin.rglob("*")):
        if not path.is_file() or path.suffix not in (".md", ".json"):
            continue
        text = path.read_text(encoding="utf-8")
        for line in text.splitlines():
            for match in TITLE_ID_PATTERN.finditer(line):
                tid = match.group(1)
                if tid in found:
                    found[tid].update(COMPILATION_PATTERN.findall(line))
    return {tid: sorted(values) for tid, values in found.items()}


def latest_registered_compilation(frl: Any, title_id: str, payload: dict[str, Any]) -> str | None:
    versions = payload.get("versions")
    if not isinstance(versions, list):
        title_url_fn = getattr(frl, "title_url", None)
        api_get_fn = getattr(frl, "api_get", None)
        if callable(title_url_fn) and callable(api_get_fn):
            title_payload = api_get_fn(title_url_fn(title_id))
            if isinstance(title_payload, dict):
                versions = title_payload.get("versions")
    if not isinstance(versions, list):
        return None
    registered = [v for v in versions if isinstance(v, dict) and v.get("registerId")]
    if not registered:
        return None
    best = max(
        registered,
        key=lambda v: (
            bool(v.get("isLatest")),
            str(v.get("start") or ""),
            str(v.get("registeredAt") or ""),
            str(v.get("registerId") or ""),
        ),
    )
    return str(best["registerId"])


def live_frl_checks(root: Path, today: dt.date) -> list[dict[str, Any]]:
    frl = load_frl_lookup(root)
    recorded = recorded_compilations(root)
    results: list[dict[str, Any]] = []
    for tid, label in TRACKED_COMMONWEALTH_TITLES.items():
        rec = recorded.get(tid, [])
        try:
            payload = frl.check(tid, today.isoformat())
            title = payload.get("title") or {}
            version = payload.get("version") or {}
            currency_flags = payload.get("currencyFlags") or {}
            live_register_id = version.get("registerId")
            uncompiled = live_register_id is None
            has_unincorporated = bool(
                title.get("hasCommencedUnincorporatedAmendments")
                or currency_flags.get("currentTitleHasCommencedUnincorporatedAmendments")
                or version.get("hasUnincorporatedAmendments")
                or currency_flags.get("versionHasUnincorporatedAmendments")
            )
            latest_registered = (
                latest_registered_compilation(frl, tid, payload) if uncompiled else live_register_id
            )
            changed = bool(
                rec
                and (
                    (latest_registered and latest_registered not in rec)
                    or uncompiled
                    or has_unincorporated
                )
            )
            results.append(
                {
                    "titleId": tid,
                    "label": label,
                    "recordedCompilations": rec,
                    "liveRegisterId": live_register_id,
                    "latestRegisteredCompilation": latest_registered,
                    "uncompiled": uncompiled,
                    "hasCommencedUnincorporatedAmendments": has_unincorporated,
                    "liveStatus": title.get("status"),
                    "changed": changed,
                    "error": None,
                }
            )
        except Exception as exc:
            results.append(
                {
                    "titleId": tid,
                    "label": label,
                    "recordedCompilations": rec,
                    "liveRegisterId": None,
                    "latestRegisteredCompilation": None,
                    "uncompiled": False,
                    "hasCommencedUnincorporatedAmendments": False,
                    "liveStatus": None,
                    "changed": False,
                    "error": str(exc),
                }
            )
    return results


def format_live_frl_cell(item: dict[str, Any]) -> str:
    live_id = item.get("liveRegisterId")
    has_unincorporated = bool(item.get("hasCommencedUnincorporatedAmendments"))
    if live_id:
        if has_unincorporated:
            return f"{live_id} (hasCommencedUnincorporatedAmendments)"
        return str(live_id)
    if item.get("uncompiled"):
        status = (
            "uncompiled (hasCommencedUnincorporatedAmendments)"
            if has_unincorporated
            else "uncompiled"
        )
        latest_reg = item.get("latestRegisteredCompilation")
        if latest_reg:
            return f"{status}; latest registered: {latest_reg}"
        return status
    return "n/a"


def build_report(
    root: Path = ROOT,
    today: dt.date | None = None,
    stale_days: int = 30,
    live_frl: bool = False,
) -> dict[str, Any]:
    as_at = today or dt.date.today()
    areas = area_currency(root, as_at)
    watches = watch_register_items(root, as_at, stale_days)
    court_ai = unread_court_ai_protocols(root)
    pending_deadlines = pending_deadline_entries(root)
    frl_checks = live_frl_checks(root, as_at) if live_frl else []
    return {
        "as_at": as_at.isoformat(),
        "stale_days_threshold": stale_days,
        "areas": areas,
        "areas_due_or_expired": [a for a in areas if a["status"] != "ok"],
        "watch_items": watches,
        "stale_watch_items": [w for w in watches if w["stale"]],
        "court_ai_protocols": court_ai,
        "pending_deadline_entries": pending_deadlines,
        "live_frl_checks": frl_checks,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines: list[str] = [
        f"# Currency Check Report ({report['as_at']})",
        "",
        "## Practice area `lawCheckedOn` status",
        "",
        "| Area | Skills | Law checked | Age (days) | Days to 183d limit | Status |",
        "| --- | :---: | :---: | :---: | :---: | :---: |",
    ]
    for area in report["areas"]:
        lines.append(
            f"| `{area['id']}` | {area['skillCount']} | {area['lawCheckedOn']} | "
            f"{area['ageDays']} | {area['daysRemaining']} | {area['status']} |"
        )

    lines.extend(["", f"## Watch-register items (stale > {report['stale_days_threshold']} days)", ""])
    stale = report["stale_watch_items"]
    if not stale:
        lines.append("All watch-register items reviewed within threshold.")
    else:
        lines.append("| Skill | Item ID | Last reviewed | Days since review |")
        lines.append("| --- | --- | :---: | :---: |")
        for item in stale:
            reviewed = item["reviewed_on"] or "never"
            days = str(item["days_since_review"]) if item["days_since_review"] is not None else "n/a"
            lines.append(f"| `{item['skill']}` | `{item['id']}` | {reviewed} | {days} |")

    court_ai = report["court_ai_protocols"]
    lines.extend(["", f"## Court AI protocol register (as at {court_ai['as_at']})", ""])
    unread = court_ai["unread"]
    if not unread:
        lines.append("All registered Court AI instruments have been read at the official source.")
    else:
        lines.append("| ID | Forum | Evidence state | Official source |")
        lines.append("| --- | --- | --- | --- |")
        for item in unread:
            lines.append(
                f"| `{item['id']}` | {item['forum']} | {item['evidence_state']} | {item['official_source']} |"
            )

    lines.extend(["", "## Pending procedural deadline entries", ""])
    pending = report["pending_deadline_entries"]
    if not pending:
        lines.append("No pending deadline rule entries.")
    else:
        lines.append("| Table | Kind | ID | Citation | State |")
        lines.append("| --- | --- | --- | --- | --- |")
        for item in pending:
            lines.append(
                f"| `{item['table']}` | {item['kind']} | `{item['id']}` | {item['citation']} | {item['state']} |"
            )

    if report["live_frl_checks"]:
        lines.extend(["", "## Live Federal Register of Legislation checks", ""])
        lines.append("| Title ID | Instrument | Recorded | Live | Changed | Error |")
        lines.append("| --- | --- | --- | --- | :---: | --- |")
        for item in report["live_frl_checks"]:
            rec = ", ".join(item["recordedCompilations"]) or "none"
            live = format_live_frl_cell(item)
            changed = "YES" if item["changed"] else "no"
            err = item["error"] or ""
            lines.append(f"| `{item['titleId']}` | {item['label']} | {rec} | {live} | {changed} | {err} |")

    return "\n".join(lines) + "\n"


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--today", help="Override today's date (YYYY-MM-DD)")
    parser.add_argument("--stale-days", type=int, default=30)
    parser.add_argument("--live-frl", action="store_true")
    parser.add_argument("--format", choices=("markdown", "json"), default="markdown")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    report = build_report(ROOT, today=today, stale_days=args.stale_days, live_frl=args.live_frl)
    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        sys.stdout.write(render_markdown(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
