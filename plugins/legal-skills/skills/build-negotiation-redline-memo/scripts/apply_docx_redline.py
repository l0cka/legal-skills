#!/usr/bin/env python3

from __future__ import annotations

import argparse
import datetime as dt
import difflib
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
XML_NS = "http://www.w3.org/XML/1998/namespace"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
COMMENTS_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments"
COMMENTS_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"

ET.register_namespace("w", W_NS)
ET.register_namespace("r", R_NS)


def qn(tag: str) -> str:
    return f"{{{W_NS}}}{tag}"


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def paragraph_text(p_elem: ET.Element) -> str:
    parts: list[str] = []
    for run in p_elem.findall(qn("r")):
        for child in run:
            if child.tag == qn("t") and child.text:
                parts.append(child.text)
            elif child.tag == qn("tab"):
                parts.append("\t")
    return "".join(parts)


def make_text_run(text: str, *, rpr_template: ET.Element | None = None, deleted: bool = False) -> ET.Element:
    run = ET.Element(qn("r"))
    if rpr_template is not None:
        run.append(ET.fromstring(ET.tostring(rpr_template)))
    tag = qn("delText") if deleted else qn("t")
    t_elem = ET.SubElement(run, tag)
    t_elem.set(f"{{{XML_NS}}}space", "preserve")
    t_elem.text = text
    return run


def ensure_comments_xml(existing_bytes: bytes | None) -> ET.Element:
    if existing_bytes is not None:
        return ET.fromstring(existing_bytes)
    return ET.Element(qn("comments"))


def next_numeric_id(root: ET.Element, tags: tuple[str, ...]) -> int:
    highest = 0
    for tag in tags:
        for elem in root.iter(qn(tag)):
            val = elem.get(qn("id"))
            if val and val.isdigit():
                highest = max(highest, int(val))
    return highest + 1


def ensure_comments_content_type(ct_bytes: bytes) -> bytes:
    ET.register_namespace("", CT_NS)
    root = ET.fromstring(ct_bytes)
    for override in root.findall(f"{{{CT_NS}}}Override"):
        if override.get("PartName") == "/word/comments.xml":
            return ET.tostring(root, encoding="utf-8", xml_declaration=True)
    elem = ET.SubElement(root, f"{{{CT_NS}}}Override")
    elem.set("PartName", "/word/comments.xml")
    elem.set("ContentType", COMMENTS_CONTENT_TYPE)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def ensure_comments_rel(rels_bytes: bytes) -> bytes:
    ET.register_namespace("", REL_NS)
    root = ET.fromstring(rels_bytes)
    used_ids: set[str] = set()
    for rel in root.findall(f"{{{REL_NS}}}Relationship"):
        rid = rel.get("Id", "")
        used_ids.add(rid)
        if rel.get("Type") == COMMENTS_REL_TYPE:
            return ET.tostring(root, encoding="utf-8", xml_declaration=True)
    idx = 1
    while f"rId{idx}" in used_ids:
        idx += 1
    rel = ET.SubElement(root, f"{{{REL_NS}}}Relationship")
    rel.set("Id", f"rId{idx}")
    rel.set("Type", COMMENTS_REL_TYPE)
    rel.set("Target", "comments.xml")
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


TOKEN_RE = re.compile(r"\S+|\s+")


def compute_diff_ops(current_text: str, proposed_text: str, granularity: str) -> tuple[list[tuple[str, str]], str]:
    if granularity == "block":
        ops: list[tuple[str, str]] = []
        if current_text:
            ops.append(("delete", current_text))
        if proposed_text:
            ops.append(("insert", proposed_text))
        return ops, "block"
    if granularity != "word":
        raise ValueError(f"unsupported granularity: {granularity}")

    old_tokens = TOKEN_RE.findall(current_text)
    new_tokens = TOKEN_RE.findall(proposed_text)

    try:
        import diff_match_patch as dmp_module

        dmp = dmp_module.diff_match_patch()
        token_to_char: dict[str, str] = {}
        char_to_token: list[str] = []

        def encode(tokens: list[str]) -> str:
            encoded: list[str] = []
            for tok in tokens:
                ch = token_to_char.get(tok)
                if ch is None:
                    codepoint = len(char_to_token) + 1
                    if codepoint >= 0xD800:
                        codepoint += 0x800
                    ch = chr(codepoint)
                    token_to_char[tok] = ch
                    char_to_token.append(tok)
                encoded.append(ch)
            return "".join(encoded)

        raw_diffs = dmp.diff_main(encode(old_tokens), encode(new_tokens), False)
        ops = []
        for flag, chunk in raw_diffs:
            text = "".join(char_to_token[ord(ch) - 1 if ord(ch) < 0xD800 else ord(ch) - 0x801] for ch in chunk)
            if not text:
                continue
            kind = "equal" if flag == 0 else ("delete" if flag == -1 else "insert")
            if ops and ops[-1][0] == kind:
                ops[-1] = (kind, ops[-1][1] + text)
            else:
                ops.append((kind, text))
        return ops, "diff-match-patch"
    except ImportError:
        pass

    matcher = difflib.SequenceMatcher(None, old_tokens, new_tokens, autojunk=False)
    ops = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            text = "".join(old_tokens[i1:i2])
            if text:
                ops.append(("equal", text))
        elif tag == "delete":
            text = "".join(old_tokens[i1:i2])
            if text:
                ops.append(("delete", text))
        elif tag == "insert":
            text = "".join(new_tokens[j1:j2])
            if text:
                ops.append(("insert", text))
        elif tag == "replace":
            del_text = "".join(old_tokens[i1:i2])
            ins_text = "".join(new_tokens[j1:j2])
            if del_text:
                ops.append(("delete", del_text))
            if ins_text:
                ops.append(("insert", ins_text))
    return ops, "difflib"


def apply_paragraph_edit(
    p_elem: ET.Element,
    *,
    current_text: str,
    proposed_text: str,
    author: str,
    iso_date: str,
    rev_id_start: int,
    comment_id: int | None,
    granularity: str = "word",
) -> tuple[int, str]:
    full = paragraph_text(p_elem)
    start_idx = full.find(current_text)
    if start_idx == -1:
        raise ValueError("current_text not found in matched paragraph")
    end_idx = start_idx + len(current_text)

    before = full[:start_idx]
    after = full[end_idx:]

    ppr = p_elem.find(qn("pPr"))
    first_run = p_elem.find(qn("r"))
    rpr_template = first_run.find(qn("rPr")) if first_run is not None else None

    for child in list(p_elem):
        if child is not ppr:
            p_elem.remove(child)

    if before:
        p_elem.append(make_text_run(before, rpr_template=rpr_template))

    if comment_id is not None:
        c_start = ET.Element(qn("commentRangeStart"))
        c_start.set(qn("id"), str(comment_id))
        p_elem.append(c_start)

    ops, engine = compute_diff_ops(current_text, proposed_text, granularity)
    rev_id = rev_id_start
    for kind, text in ops:
        if kind == "equal":
            p_elem.append(make_text_run(text, rpr_template=rpr_template))
        elif kind == "delete":
            del_elem = ET.Element(qn("del"))
            del_elem.set(qn("id"), str(rev_id))
            del_elem.set(qn("author"), author)
            del_elem.set(qn("date"), iso_date)
            del_elem.append(make_text_run(text, rpr_template=rpr_template, deleted=True))
            p_elem.append(del_elem)
            rev_id += 1
        elif kind == "insert":
            ins_elem = ET.Element(qn("ins"))
            ins_elem.set(qn("id"), str(rev_id))
            ins_elem.set(qn("author"), author)
            ins_elem.set(qn("date"), iso_date)
            ins_elem.append(make_text_run(text, rpr_template=rpr_template))
            p_elem.append(ins_elem)
            rev_id += 1

    if comment_id is not None:
        c_end = ET.Element(qn("commentRangeEnd"))
        c_end.set(qn("id"), str(comment_id))
        p_elem.append(c_end)
        c_run = ET.Element(qn("r"))
        c_ref = ET.SubElement(c_run, qn("commentReference"))
        c_ref.set(qn("id"), str(comment_id))
        p_elem.append(c_run)

    if after:
        p_elem.append(make_text_run(after, rpr_template=rpr_template))

    return rev_id, engine


def apply_redlines(
    source_path: Path,
    edits_payload: dict[str, Any],
    output_path: Path,
    *,
    force: bool = False,
    strict: bool = True,
    granularity: str = "word",
) -> dict[str, Any]:
    if granularity not in ("word", "block"):
        raise ValueError(f"granularity must be 'word' or 'block', got {granularity!r}")
    if not source_path.is_file():
        raise FileNotFoundError(f"source .docx not found: {source_path}")
    if source_path.resolve() == output_path.resolve():
        raise ValueError("output path must differ from source path; source documents are never overwritten")
    if output_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite existing output without --force: {output_path}")

    edits = edits_payload.get("edits")
    if not isinstance(edits, list) or not edits:
        raise ValueError("edits payload requires a non-empty 'edits' list")

    default_author = str(edits_payload.get("author") or "Draft Review")
    iso_date = str(
        edits_payload.get("date")
        or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    )
    source_before = file_sha256(source_path)

    with zipfile.ZipFile(source_path, "r") as src:
        entries = {name: src.read(name) for name in src.namelist()}

    if "word/document.xml" not in entries:
        raise ValueError("source archive is missing word/document.xml")

    doc_root = ET.fromstring(entries["word/document.xml"])
    comments_root = ensure_comments_xml(entries.get("word/comments.xml"))
    rev_id = next_numeric_id(doc_root, ("del", "ins"))
    next_comment_id = next_numeric_id(comments_root, ("comment",))

    paragraphs = list(doc_root.iter(qn("p")))
    applied: list[dict[str, Any]] = []
    unmatched: list[dict[str, Any]] = []
    ambiguous: list[dict[str, Any]] = []
    comments_added = 0
    diff_engine = "block" if granularity == "block" else "difflib"

    for idx, edit in enumerate(edits):
        edit_id = str(edit.get("id") or f"edit-{idx + 1}")
        current_text = str(edit.get("current_text") or "")
        proposed_text = str(edit.get("proposed_text") if edit.get("proposed_text") is not None else "")
        author = str(edit.get("author") or default_author)
        comment_text = edit.get("comment")
        occurrence = edit.get("occurrence")

        if not current_text:
            unmatched.append({"id": edit_id, "reason": "empty current_text"})
            continue

        matches = [p for p in paragraphs if current_text in paragraph_text(p)]
        if not matches:
            unmatched.append({"id": edit_id, "current_text": current_text, "reason": "no matching paragraph"})
            continue
        if len(matches) > 1:
            if isinstance(occurrence, int) and 0 <= occurrence < len(matches):
                target_p = matches[occurrence]
            else:
                ambiguous.append(
                    {
                        "id": edit_id,
                        "current_text": current_text,
                        "match_count": len(matches),
                        "reason": "matched multiple paragraphs; supply narrower current_text or zero-based 'occurrence'",
                    }
                )
                continue
        else:
            target_p = matches[0]

        cid: int | None = None
        if comment_text:
            cid = next_comment_id
            next_comment_id += 1
            c_elem = ET.SubElement(comments_root, qn("comment"))
            c_elem.set(qn("id"), str(cid))
            c_elem.set(qn("author"), author)
            c_elem.set(qn("date"), iso_date)
            c_p = ET.SubElement(c_elem, qn("p"))
            c_p.append(make_text_run(str(comment_text)))
            comments_added += 1

        rev_id, diff_engine = apply_paragraph_edit(
            target_p,
            current_text=current_text,
            proposed_text=proposed_text,
            author=author,
            iso_date=iso_date,
            rev_id_start=rev_id,
            comment_id=cid,
            granularity=granularity,
        )
        applied.append({"id": edit_id, "comment_id": cid})

    if strict and (unmatched or ambiguous):
        return {
            "status": "refused",
            "reason": "one or more edits did not match uniquely; no output file written",
            "applied_candidates": len(applied),
            "unmatched": unmatched,
            "ambiguous": ambiguous,
            "granularity": granularity,
            "diff_engine": diff_engine,
            "source_unchanged": file_sha256(source_path) == source_before,
        }

    entries["word/document.xml"] = ET.tostring(doc_root, encoding="utf-8", xml_declaration=True)
    if comments_added > 0:
        entries["word/comments.xml"] = ET.tostring(comments_root, encoding="utf-8", xml_declaration=True)
        entries["[Content_Types].xml"] = ensure_comments_content_type(entries["[Content_Types].xml"])
        rels_key = "word/_rels/document.xml.rels"
        if rels_key in entries:
            entries[rels_key] = ensure_comments_rel(entries[rels_key])

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as dst:
        for name, data in entries.items():
            dst.writestr(name, data)

    with zipfile.ZipFile(output_path, "r") as check_archive:
        ET.fromstring(check_archive.read("word/document.xml"))
        if comments_added > 0:
            ET.fromstring(check_archive.read("word/comments.xml"))

    return {
        "status": "created",
        "source": str(source_path),
        "output": str(output_path),
        "granularity": granularity,
        "diff_engine": diff_engine,
        "applied": applied,
        "unmatched": unmatched,
        "ambiguous": ambiguous,
        "comments_added": comments_added,
        "source_unchanged": file_sha256(source_path) == source_before,
        "verified_xml": True,
        "disclaimer": "DRAFT - LAWYER REVIEW REQUIRED. Inspect every tracked change and margin comment in Word before sharing.",
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Apply OOXML tracked changes and comments to a copy of a Word (.docx) contract without modifying the source."
    )
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--edits", type=Path, help="Edits JSON file (defaults to stdin)")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--granularity", choices=("word", "block"), default="word")
    parser.add_argument("--force", action="store_true")
    parser.add_argument("--allow-partial", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        raw = args.edits.read_text(encoding="utf-8") if args.edits else sys.stdin.read()
        payload = json.loads(raw)
        result = apply_redlines(
            args.source,
            payload,
            args.output,
            force=args.force,
            strict=not args.allow_partial,
            granularity=args.granularity,
        )
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "created" else 1


if __name__ == "__main__":
    raise SystemExit(main())
