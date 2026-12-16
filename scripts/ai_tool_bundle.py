#!/usr/bin/env python3

from __future__ import annotations

import argparse
import ast
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ai_tool_workbooks  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins" / "legal-skills"
TEMPLATES = PLUGIN / "ai-tool"
TOP = "legal-skills"
PROFILES = ("no-code", "offline-python")
DEFAULT_PROFILE = "no-code"
NETWORK_ONLY_SCRIPT_SKILLS = frozenset(
    {
        "check-commonwealth-legislation",
        "trace-commonwealth-legislative-change",
    }
)
SECTION_HEADING = "## AI-tool mode"
NO_CODE_DIR = "no-code"
NO_CODE_NAME = "no-code.md"
NO_CODE_LINE = f"Follow the [no-code procedure]({NO_CODE_NAME}) for this skill.\n\n"
CODE_REGION = re.compile(
    r"^[ \t]*<!-- ai-tool:code -->.*?<!-- /ai-tool:code -->[ \t]*\n?|<!-- ai-tool:code -->.*?<!-- /ai-tool:code -->",
    re.DOTALL | re.MULTILINE,
)
CODE_BLOCK = re.compile(
    r"(?:^[ \t]*<!-- ai-tool:code -->[ \t]*\n|<!-- ai-tool:code -->)"
    r"(.*?)"
    r"(?:^[ \t]*<!-- /ai-tool:code -->[ \t]*\n?|<!-- /ai-tool:code -->)",
    re.DOTALL | re.MULTILINE,
)
AI_TOOL_SECTION = re.compile(
    rf"\n?^{re.escape(SECTION_HEADING)}\b.*?(?=^## |\Z)",
    re.DOTALL | re.MULTILINE,
)
GENERATED_HEADER = re.compile(r"\A<!-- GENERATED FILE.*?-->\n", re.DOTALL)
BUNDLE_TEXT = re.compile(r"<!-- ai-tool:bundle: (.*?) -->", re.DOTALL)
HASH_WORDS = re.compile(r"\bsha-?256\b|\bfingerprint\w*|\bhash\w*", re.IGNORECASE)
COMPUTE_HASH = re.compile(r"\b(?:compute|calculate|generate|capture|produce)\b[^.\n]*(?:sha-?256|fingerprint|hash)", re.IGNORECASE)
NEGATED = re.compile(r"\bnot\b|\bnever\b|\bno\b", re.IGNORECASE)
JSON_CODE_WORDS = re.compile(r"\.py\b|python|\bscripts/", re.IGNORECASE)
HASH_ALLOWED = ("not computed", "never state, estimate")
HASH_FACT_FILES = {"skills/format-aglc4-citations/references/source-map.md"}
ANY_MARKER = re.compile(r"<!--\s*/?ai-tool:")
CODE_WORDS = re.compile(r"\bscripts?\b|\.py\b|python", re.IGNORECASE)
EXCLUDED_TOPS = {
    "evals", "benchmarks", "tests", "scripts", "docs", "plugins", "areas", "agents",
    ".claude-plugin", ".codex-plugin", ".cursor-plugin", ".github",
}
OFFLINE_EXCLUDED_TOPS = EXCLUDED_TOPS - {"scripts"}
SKIP_NAMES = {".DS_Store", "Thumbs.db"}
SKIP_DIRS = {"__pycache__", "scripts", "agents", "evals"}
SCRIPT_SKIP_DIRS = {"__pycache__", "agents", "evals"}
MARKDOWN_LINK = re.compile(r"\]\(([^)\s]+)")
CROSS_SKILL_SCRIPT = re.compile(r"(?:\.\./|skills/)([a-z0-9-]+)/scripts/([A-Za-z0-9_.-]+\.py)")
PATH_TOKEN = re.compile(r"[A-Za-z0-9_.~<>*-]*/[A-Za-z0-9_.~/<>*-]*")
FRONT_DESCRIPTION = re.compile(r"^description:\s*(.*)$", re.MULTILINE)
FIXED_TIME = (1980, 1, 1, 0, 0, 0)
ENTRY_FULL = (
    "Match the task to one skill below. If several apply, start with\n"
    "   `route-legal-fact-pattern`, which orders them. For any case citation start\n"
    "   with `route-case-citation`."
)
ENTRY_AREA = (
    "Match the task to one skill below. This zip holds one practice area; skills\n"
    "   from other areas are in the full bundle."
)
BUNDLE_INTRO_NO_CODE = "for AI\ntools that run no code"
BUNDLE_INTRO_OFFLINE_PYTHON = "for AI\ntools with an offline Python runtime"
RUNTIME_NOTE_NO_CODE = (
    "## What this bundle cannot do\n\n"
    "No code runs here, and the model never does date arithmetic. Each skill that\n"
    "needs code has a `no-code.md` procedure beside its `SKILL.md`, linked below.\n"
    "Deadline dates come only from `references/deadline-calculator.xlsx`, a\n"
    "spreadsheet a person fills and reads; without it a deadline is identify-only:\n"
    "the rule, its source, the inputs a person needs and `not computed`.\n"
    "Legislation checks give the official source and search steps unless the tool\n"
    "can browse. Hashes and fingerprints are not computed. Read\n"
    "`references/ai-tool-mode.md` once before the first task."
)
RUNTIME_NOTE_OFFLINE_PYTHON = (
    "## Runtime rules (offline Python)\n\n"
    "Shipped Python scripts in `skills/<name>/scripts/` run offline with no\n"
    "internet access and cannot `pip install`. Run them for deterministic deadline\n"
    "arithmetic, citation parsing, document and schedule generation, redlines, and\n"
    "inventory validation. `references/deadline-calculator.xlsx` is also included\n"
    "as a human-review fallback.\n\n"
    "The two live Federal Register of Legislation skills\n"
    "(`check-commonwealth-legislation` and `trace-commonwealth-legislative-change`)\n"
    "omit their network scripts and ship `no-code.md` procedures instead. Live\n"
    "legislation and judgment verification requires the host's built-in browsing\n"
    "(official publishers only) or lawyer-uploaded official copies; otherwise fail\n"
    "closed (`NOT VERIFIED` or `UNVERIFIABLE`). Read `references/ai-tool-mode.md`\n"
    "once before the first task."
)
FILES_NOTE_NO_CODE = (
    "- `skills/<name>/SKILL.md`: one workflow per skill, with its `references/`.\n"
    "- `skills/<name>/no-code.md`: the replacement for a step that needs code.\n"
    "- `references/`: shared source methods, schemas, rule tables, holiday data\n"
    "  and the deadline calculator workbook.\n"
    "- `catalog.json`: practice areas and their skills.\n"
    "- `PRIVACY.md`, `LICENSE`, `VERSION`."
)
FILES_NOTE_OFFLINE_PYTHON = (
    "- `skills/<name>/SKILL.md`: one workflow per skill, with its `references/`.\n"
    "- `skills/<name>/scripts/`: offline Python helpers for script-backed skills\n"
    "  (omitted for the two network-only Federal Register skills).\n"
    "- `skills/<name>/no-code.md`: manual procedure for the two network-only\n"
    "  Federal Register skills.\n"
    "- `references/`: shared source methods, schemas, rule tables, holiday data\n"
    "  and the deadline calculator workbook.\n"
    "- `catalog.json`: practice areas and their skills.\n"
    "- `PRIVACY.md`, `LICENSE`, `VERSION`."
)
INLINE_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")


class BundleError(Exception):
    pass


def validate_profile(profile: str) -> str:
    if profile not in PROFILES:
        raise BundleError(f"unknown profile: {profile}")
    return profile


def load_catalog() -> dict:
    return json.loads((PLUGIN / "catalog.json").read_text(encoding="utf-8"))


def plugin_version() -> str:
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    return manifest["version"]


def script_backed_skills(plugin: Path = PLUGIN) -> list[str]:
    return sorted(p.parent.name for p in (plugin / "skills").glob("*/scripts") if p.is_dir())


def code_dependent_skills(plugin: Path = PLUGIN) -> list[str]:
    return sorted(
        path.parent.name
        for path in (plugin / "skills").glob("*/SKILL.md")
        if SECTION_HEADING in path.read_text(encoding="utf-8")
    )


def no_code_problems(plugin: Path) -> list[str]:
    folder = plugin / "ai-tool" / NO_CODE_DIR
    needed = set(code_dependent_skills(plugin))
    present = {path.stem for path in folder.glob("*.md")} if folder.is_dir() else set()
    problems = [f"skills/{skill}/SKILL.md: has an AI-tool mode section but no ai-tool/{NO_CODE_DIR}/{skill}.md replacement" for skill in sorted(needed - present)]
    problems += [f"ai-tool/{NO_CODE_DIR}/{skill}.md: no skill with an AI-tool mode section has this name" for skill in sorted(present - needed)]
    return problems


def source_problems(plugin: Path = PLUGIN) -> list[str]:
    problems: list[str] = no_code_problems(plugin)
    for skill in script_backed_skills(plugin):
        path = plugin / "skills" / skill / "SKILL.md"
        text = path.read_text(encoding="utf-8") if path.is_file() else ""
        if SECTION_HEADING not in text:
            problems.append(f"skills/{skill}/SKILL.md: has scripts but no '{SECTION_HEADING}' section")
        if "<!-- ai-tool:code -->" not in text:
            problems.append(f"skills/{skill}/SKILL.md: has scripts but marks no code-only passage with ai-tool:code")
    for path in sorted((plugin / "skills").glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        if "<!-- ai-tool:code -->" in text and SECTION_HEADING not in text:
            problems.append(f"{path.relative_to(plugin)}: marks code-only passages but has no '{SECTION_HEADING}' section")
    for path in sorted(plugin.rglob("*.md")):
        text = path.read_text(encoding="utf-8")
        if text.count("<!-- ai-tool:code -->") != text.count("<!-- /ai-tool:code -->"):
            problems.append(f"{path.relative_to(plugin)}: unbalanced ai-tool:code markers")
    return problems


def skill_description(skill: str) -> str:
    text = (PLUGIN / "skills" / skill / "SKILL.md").read_text(encoding="utf-8")
    match = FRONT_DESCRIPTION.search(text.split("\n---\n", 1)[0])
    if not match:
        raise BundleError(f"skills/{skill}/SKILL.md: no description")
    return match.group(1).strip().strip("\"'")


def strip_code_regions(text: str) -> str:
    return GENERATED_HEADER.sub("", BUNDLE_TEXT.sub(r"\1", CODE_REGION.sub("", text)))


def block_targets_omitted_content(block: str, base_dir: str) -> bool:
    for skill in NETWORK_ONLY_SCRIPT_SKILLS:
        if f"skills/{skill}/scripts/" in block or f"../{skill}/scripts/" in block:
            return True
    for target in MARKDOWN_LINK.findall(block):
        target = target.split("#", 1)[0]
        if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
            continue
        resolved = normalise(base_dir, target.lstrip("/")) if not target.startswith("/") else normalise("", target)
        if resolved is None or resolved.split("/", 1)[0] in OFFLINE_EXCLUDED_TOPS:
            return True
    return False


def keep_code_regions(text: str, base_dir: str = "") -> str:
    text = GENERATED_HEADER.sub("", BUNDLE_TEXT.sub("", text))

    def replace_block(match: re.Match[str]) -> str:
        inner = match.group(1)
        if block_targets_omitted_content(inner, base_dir):
            return ""
        return inner

    return CODE_BLOCK.sub(replace_block, text)


def strip_ai_tool_section(text: str) -> str:
    if SECTION_HEADING not in text:
        return text
    return AI_TOOL_SECTION.sub("", text).rstrip() + "\n"


def link_no_code(text: str) -> str:
    return re.sub(rf"^{re.escape(SECTION_HEADING)}\n\n", lambda m: m.group(0) + NO_CODE_LINE, text, count=1, flags=re.MULTILINE)


def tree_files(base: Path, rel_prefix: str, skip_dirs: set[str] | None = None) -> dict[str, bytes]:
    blocked = SKIP_DIRS if skip_dirs is None else skip_dirs
    files: dict[str, bytes] = {}
    for path in sorted(base.rglob("*")):
        parts = path.relative_to(base).parts
        if not path.is_file() or path.name in SKIP_NAMES or blocked & set(parts) or path.suffix == ".pyc":
            continue
        files[f"{rel_prefix}/{'/'.join(parts)}"] = path.read_bytes()
    return files


def script_files(base: Path, rel_prefix: str) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for path in sorted(base.rglob("*.py")):
        parts = path.relative_to(base).parts
        if not path.is_file() or path.name in SKIP_NAMES or SCRIPT_SKIP_DIRS & set(parts):
            continue
        files[f"{rel_prefix}/{'/'.join(parts)}"] = path.read_bytes()
    return files


def sibling_python_imports(script_path: Path) -> set[Path]:
    discovered: set[Path] = set()
    queue = [script_path]
    scripts_dir = script_path.parent
    while queue:
        current = queue.pop()
        if current in discovered or not current.is_file():
            continue
        discovered.add(current)
        try:
            tree = ast.parse(current.read_text(encoding="utf-8"), filename=str(current))
        except (OSError, UnicodeDecodeError, SyntaxError):
            continue
        for node in ast.walk(tree):
            names: list[str] = []
            if isinstance(node, ast.Import):
                names = [alias.name.split(".", 1)[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module.split(".", 1)[0]]
            for mod in names:
                candidate = scripts_dir / f"{mod}.py"
                if candidate.is_file() and candidate not in discovered:
                    queue.append(candidate)
    return discovered


def referenced_cross_area_scripts(files: dict[str, bytes]) -> dict[str, bytes]:
    extra: dict[str, bytes] = {}
    for name, data in files.items():
        if not name.endswith(".md") or not name.startswith("skills/"):
            continue
        skill_name = name.split("/", 2)[1]
        if skill_name in NETWORK_ONLY_SCRIPT_SKILLS:
            continue
        text = data.decode("utf-8")
        for other_skill, script_name in CROSS_SKILL_SCRIPT.findall(text):
            if other_skill in NETWORK_ONLY_SCRIPT_SKILLS:
                continue
            target = PLUGIN / "skills" / other_skill / "scripts" / script_name
            if not target.is_file():
                continue
            for needed in sorted(sibling_python_imports(target)):
                rel = f"skills/{other_skill}/scripts/{needed.relative_to(target.parent).as_posix()}"
                if rel not in files:
                    extra[rel] = needed.read_bytes()
    return extra


def render_router(areas: list[dict], version: str, whole: bool, profile: str = DEFAULT_PROFILE) -> str:
    validate_profile(profile)
    blocks = []
    for area in areas:
        lines = [f"### {area['displayName']}", "", area["shortDescription"], ""]
        for skill in area["skills"]:
            line = f"- [`{skill}`](skills/{skill}/SKILL.md): {skill_description(skill)}"
            needs_no_code = (
                (TEMPLATES / NO_CODE_DIR / f"{skill}.md").is_file()
                and (profile == "no-code" or skill in NETWORK_ONLY_SCRIPT_SKILLS)
            )
            if needs_no_code:
                line += f" No-code: [procedure](skills/{skill}/{NO_CODE_NAME})."
            lines.append(line)
        blocks.append("\n".join(lines))
    template = (TEMPLATES / "ROUTER.template.md").read_text(encoding="utf-8")
    entry = ENTRY_FULL if whole else ENTRY_AREA
    bundle_intro = BUNDLE_INTRO_NO_CODE if profile == "no-code" else BUNDLE_INTRO_OFFLINE_PYTHON
    runtime_note = RUNTIME_NOTE_NO_CODE if profile == "no-code" else RUNTIME_NOTE_OFFLINE_PYTHON
    files_note = FILES_NOTE_NO_CODE if profile == "no-code" else FILES_NOTE_OFFLINE_PYTHON
    return (
        template.replace("{{bundle_intro}}", bundle_intro)
        .replace("{{version}}", version)
        .replace("{{entry}}", entry)
        .replace("{{runtime_note}}", runtime_note)
        .replace("{{areas}}", "\n\n".join(blocks))
        .replace("{{files_note}}", files_note)
    )


def unlink_missing_skill_links(files: dict[str, bytes], elsewhere: set[str]) -> dict[str, bytes]:
    out = dict(files)
    for name, data in files.items():
        if not name.endswith(".md"):
            continue
        base_dir = name.rsplit("/", 1)[0] if "/" in name else ""

        def unlink(match: re.Match[str]) -> str:
            target = match.group(2).split("#", 1)[0]
            resolved = normalise(base_dir, target) if target and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) else None
            if resolved in elsewhere and resolved.startswith("skills/"):
                return match.group(1)
            return match.group(0)

        out[name] = INLINE_LINK.sub(unlink, data.decode("utf-8")).encode("utf-8")
    return out


def skill_of_path(name: str) -> str | None:
    parts = name.split("/")
    if len(parts) >= 3 and parts[0] == "skills":
        return parts[1]
    return None


def _build_files(
    area: str | None = None,
    version: str | None = None,
    profile: str = DEFAULT_PROFILE,
    full_names: set[str] | None = None,
    workbooks: dict[str, bytes] | None = None,
) -> dict[str, bytes]:
    validate_profile(profile)
    version = version or plugin_version()
    catalog = load_catalog()
    areas = catalog["areas"]
    if area is not None:
        areas = [a for a in areas if a["id"] == area]
        if not areas:
            raise BundleError(f"unknown practice area: {area}")
    skills = [skill for a in areas for skill in a["skills"]]

    files: dict[str, bytes] = {}
    for skill in skills:
        base = PLUGIN / "skills" / skill
        files[f"skills/{skill}/SKILL.md"] = (base / "SKILL.md").read_bytes()
        for sub in ("references", "assets"):
            if (base / sub).is_dir():
                files.update(tree_files(base / sub, f"skills/{skill}/{sub}"))
        if profile == "offline-python" and skill not in NETWORK_ONLY_SCRIPT_SKILLS:
            if (base / "scripts").is_dir():
                files.update(script_files(base / "scripts", f"skills/{skill}/scripts"))
        no_code = TEMPLATES / NO_CODE_DIR / f"{skill}.md"
        include_no_code = no_code.is_file() and (profile == "no-code" or skill in NETWORK_ONLY_SCRIPT_SKILLS)
        if include_no_code:
            files[f"skills/{skill}/{NO_CODE_NAME}"] = no_code.read_bytes()
            files[f"skills/{skill}/SKILL.md"] = link_no_code(files[f"skills/{skill}/SKILL.md"].decode("utf-8")).encode("utf-8")
    files.update(tree_files(PLUGIN / "references", "references"))
    files.update(ai_tool_workbooks.bundle_workbooks(PLUGIN) if workbooks is None else workbooks)
    for name in ("PRIVACY.md", "LICENSE"):
        files[name] = (PLUGIN / name).read_bytes()

    for name, data in list(files.items()):
        if not name.endswith(".md"):
            continue
        text = data.decode("utf-8")
        if profile == "no-code":
            files[name] = strip_code_regions(text).encode("utf-8")
        else:
            owner = skill_of_path(name)
            if owner in NETWORK_ONLY_SCRIPT_SKILLS:
                files[name] = strip_code_regions(text).encode("utf-8")
            else:
                base_dir = name.rsplit("/", 1)[0] if "/" in name else ""
                transformed = keep_code_regions(text, base_dir)
                if name.startswith("skills/") and name.endswith("/SKILL.md"):
                    transformed = strip_ai_tool_section(transformed)
                files[name] = transformed.encode("utf-8")

    if profile == "offline-python" and area is not None:
        files.update(referenced_cross_area_scripts(files))

    if area is not None:
        all_names = full_names if full_names is not None else set(_build_files(None, version, profile, workbooks=workbooks))
        files = unlink_missing_skill_links(files, all_names - set(files))

    scoped = dict(catalog, areas=areas)
    files["catalog.json"] = (json.dumps(scoped, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    files["ROUTER.md"] = render_router(areas, version, area is None, profile=profile).encode("utf-8")
    files["reference/firm/README.md"] = (TEMPLATES / "firm-README.md").read_bytes()
    version_label = "AI-tool" if profile == "no-code" else "offline-python"
    files["VERSION"] = f"Legal Skills {version_label} bundle {version}\n".encode("utf-8")
    return files


def build_files(area: str | None = None, version: str | None = None, profile: str = DEFAULT_PROFILE) -> dict[str, bytes]:
    return _build_files(area=area, version=version, profile=profile)


def normalise(base_dir: str, target: str) -> str | None:
    parts: list[str] = []
    for seg in f"{base_dir}/{target}".split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            if not parts:
                return None
            parts.pop()
        else:
            parts.append(seg)
    return "/".join(parts)


def check_files(files: dict[str, bytes], profile: str = DEFAULT_PROFILE) -> list[str]:
    validate_profile(profile)
    problems: list[str] = []
    names = set(files)
    if profile == "offline-python":
        for name in sorted(names):
            parts = name.split("/")
            if parts[0] in EXCLUDED_TOPS:
                problems.append(f"{name}: excluded top-level path in offline-python bundle")
            if "__pycache__" in parts or name.endswith(".pyc") or parts[-1] in SKIP_NAMES:
                problems.append(f"{name}: cache or system file in offline-python bundle")
            if "agents" in parts or "evals" in parts:
                problems.append(f"{name}: excluded directory in offline-python bundle")
            owner = skill_of_path(name)
            if owner in NETWORK_ONLY_SCRIPT_SKILLS and "/scripts/" in name:
                problems.append(f"{name}: network-only script must not be bundled in offline-python profile")
            if owner is not None and owner not in NETWORK_ONLY_SCRIPT_SKILLS and name.endswith(f"/{NO_CODE_NAME}"):
                problems.append(f"{name}: offline skill must not ship {NO_CODE_NAME} in offline-python profile")
            if name.endswith(".py"):
                try:
                    ast.parse(files[name].decode("utf-8"), filename=name)
                except (UnicodeDecodeError, SyntaxError) as exc:
                    problems.append(f"{name}: Python syntax error: {exc}")

    for name in sorted(names):
        if not name.endswith(".md"):
            continue
        text = files[name].decode("utf-8")
        base_dir = name.rsplit("/", 1)[0] if "/" in name else ""
        if ANY_MARKER.search(text):
            problems.append(f"{name}: leftover ai-tool marker")
        owner = skill_of_path(name)
        strict_no_code = profile == "no-code" or owner in NETWORK_ONLY_SCRIPT_SKILLS
        in_ai_section = False
        for lineno, line in enumerate(text.splitlines(), 1):
            if line.startswith(SECTION_HEADING):
                in_ai_section = True
            elif line.startswith("## "):
                in_ai_section = False
            if strict_no_code:
                compute = COMPUTE_HASH.search(line)
                if compute and not NEGATED.search(line[: compute.start()]):
                    problems.append(f"{name}:{lineno}: tells a no-code host to compute a hash or fingerprint: {line.strip()[:80]}")
                elif (
                    HASH_WORDS.search(line)
                    and not in_ai_section
                    and name not in HASH_FACT_FILES
                    and not any(phrase in line for phrase in HASH_ALLOWED)
                ):
                    problems.append(f"{name}:{lineno}: tells a no-code host to compute a hash or fingerprint: {line.strip()[:80]}")
                if CODE_WORDS.search(line):
                    problems.append(f"{name}:{lineno}: references code or a script: {line.strip()[:80]}")
            for target in MARKDOWN_LINK.findall(line):
                target = target.split("#", 1)[0]
                if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target):
                    continue
                resolved = normalise(base_dir, target.lstrip("/")) if not target.startswith("/") else normalise("", target)
                is_dir_ok = resolved is not None and any(n.startswith(resolved.rstrip("/") + "/") for n in names)
                if resolved is None or (resolved not in names and not is_dir_ok):
                    problems.append(f"{name}:{lineno}: link does not resolve inside the bundle: {target}")
            stripped = re.sub(r"\]\([^)]*\)", "]", line)
            excluded = EXCLUDED_TOPS if strict_no_code else OFFLINE_EXCLUDED_TOPS
            for token in PATH_TOKEN.findall(stripped):
                if token.split("/", 1)[0] in excluded:
                    problems.append(f"{name}:{lineno}: references a path outside the bundle: {token}")
            if profile == "offline-python" and not strict_no_code:
                for net_skill in NETWORK_ONLY_SCRIPT_SKILLS:
                    if f"skills/{net_skill}/scripts/" in line or f"../{net_skill}/scripts/" in line:
                        problems.append(f"{name}:{lineno}: references omitted network-only script in {net_skill}")
                if owner is not None:
                    for other_skill, script_name in CROSS_SKILL_SCRIPT.findall(line):
                        expected = f"skills/{other_skill}/scripts/{script_name}"
                        if expected not in names:
                            problems.append(f"{name}:{lineno}: cross-skill script missing from bundle: {expected}")

    if profile == "no-code":
        for name in sorted(names):
            if name.endswith(".json") and name != "catalog.json":
                for lineno, line in enumerate(files[name].decode("utf-8").splitlines(), 1):
                    if JSON_CODE_WORDS.search(line):
                        problems.append(f"{name}:{lineno}: references code or a script path: {line.strip()[:80]}")
        for skill in script_backed_skills():
            path = f"skills/{skill}/SKILL.md"
            if path in names and SECTION_HEADING not in files[path].decode("utf-8"):
                problems.append(f"{path}: script-backed skill has no '{SECTION_HEADING}' section")
        for name in sorted(names):
            if not (name.startswith("skills/") and name.endswith("/SKILL.md")):
                continue
            text = files[name].decode("utf-8")
            if SECTION_HEADING not in text:
                continue
            procedure = name.rsplit("/", 1)[0] + "/" + NO_CODE_NAME
            if procedure not in names:
                problems.append(f"{name}: code-dependent skill has no {NO_CODE_NAME} replacement")
            elif f"]({NO_CODE_NAME})" not in text.split(SECTION_HEADING, 1)[1]:
                problems.append(f"{name}: AI-tool mode section does not link {NO_CODE_NAME}")
    else:
        for skill in sorted(NETWORK_ONLY_SCRIPT_SKILLS):
            path = f"skills/{skill}/SKILL.md"
            if path not in names:
                continue
            text = files[path].decode("utf-8")
            if SECTION_HEADING not in text:
                problems.append(f"{path}: network-only skill has no '{SECTION_HEADING}' section")
                continue
            procedure = f"skills/{skill}/{NO_CODE_NAME}"
            if procedure not in names:
                problems.append(f"{path}: network-only skill has no {NO_CODE_NAME} replacement")
            elif f"]({NO_CODE_NAME})" not in text.split(SECTION_HEADING, 1)[1]:
                problems.append(f"{path}: AI-tool mode section does not link {NO_CODE_NAME}")
        for skill in script_backed_skills():
            if skill in NETWORK_ONLY_SCRIPT_SKILLS:
                continue
            path = f"skills/{skill}/SKILL.md"
            if path not in names:
                continue
            if not any(n.startswith(f"skills/{skill}/scripts/") and n.endswith(".py") for n in names):
                problems.append(f"{path}: offline script-backed skill is missing its bundled scripts")
    return problems


def validate_all(profile: str | None = None) -> list[str]:
    problems = source_problems()
    if problems:
        return problems
    profiles = PROFILES if profile is None else (validate_profile(profile),)
    area_ids = [a["id"] for a in load_catalog()["areas"]]
    workbooks = ai_tool_workbooks.bundle_workbooks(PLUGIN)
    for prof in profiles:
        full_files = _build_files(None, profile=prof, workbooks=workbooks)
        full_names = set(full_files)
        found = check_files(full_files, profile=prof)
        problems.extend(f"[{prof}:full] {p}" for p in found)
        for area in area_ids:
            files = _build_files(area, profile=prof, full_names=full_names, workbooks=workbooks)
            found = check_files(files, profile=prof)
            problems.extend(f"[{prof}:{area}] {p}" for p in found)
    return problems


def write_zip(files: dict[str, bytes], zip_path: Path) -> None:
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    tmp = zip_path.with_suffix(".zip.tmp")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in sorted(files):
            info = zipfile.ZipInfo(f"{TOP}/{name}", FIXED_TIME)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3
            info.external_attr = 0o644 << 16
            archive.writestr(info, files[name])
    tmp.replace(zip_path)


def build(dist: Path, area: str | None, version: str, profile: str = DEFAULT_PROFILE) -> Path:
    validate_profile(profile)
    files = build_files(area, version, profile=profile)
    problems = check_files(files, profile=profile)
    if problems:
        raise BundleError("\n".join(problems))
    prefix = "legal-skills-ai" if profile == "no-code" else "legal-skills-offline-python"
    stem = f"{prefix}-{area}-{version}" if area else f"{prefix}-{version}"
    zip_path = dist / f"{stem}.zip"
    write_zip(files, zip_path)
    return zip_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the AI-tool bundle zip (no-code or offline-python).")
    parser.add_argument("version", nargs="?", help="defaults to the plugin version")
    parser.add_argument("--dist", type=Path, default=ROOT / "dist")
    parser.add_argument("--area", help="build a zip for one practice area")
    parser.add_argument("--all-areas", action="store_true", help="also build one zip per practice area")
    parser.add_argument("--profile", choices=PROFILES, default=DEFAULT_PROFILE, help="bundle runtime profile")
    args = parser.parse_args(argv)
    version = args.version or plugin_version()
    if not re.fullmatch(r"[A-Za-z0-9._-]+", version):
        print(f"BUNDLE_FAIL: invalid version {version}", file=sys.stderr)
        return 1
    targets: list[str | None] = []
    if args.area:
        targets.append(args.area)
    else:
        targets.append(None)
        if args.all_areas:
            targets.extend(a["id"] for a in load_catalog()["areas"])
    try:
        for target in targets:
            zip_path = build(args.dist.resolve(), target, version, profile=args.profile)
            with zipfile.ZipFile(zip_path) as archive:
                count = len(archive.namelist())
            print(f"BUNDLE_OK profile={args.profile} files={count} zip={zip_path}")
    except BundleError as exc:
        print(f"BUNDLE_FAIL:\n{exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
