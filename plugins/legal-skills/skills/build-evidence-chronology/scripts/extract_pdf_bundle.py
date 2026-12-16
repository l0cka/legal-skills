#!/usr/bin/env python3

from __future__ import annotations

import argparse
import hashlib
import importlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

BATES_RE = re.compile(
    r"\b(?:[A-Z]{2,6}\.\d{3,4}\.\d{3,4}\.\d{3,6}|[A-Z]{2,6}-\d{4,10}|EX-\d{1,4}[A-Z]?)\b"
)


def _try_import(name: str) -> Any:
    try:
        return importlib.import_module(name)
    except ImportError:
        return None


def detect_backends() -> dict[str, bool]:
    has_pdfplumber = _try_import("pdfplumber") is not None
    has_pypdf = _try_import("pypdf") is not None
    has_pikepdf = _try_import("pikepdf") is not None
    has_pdftotext = shutil.which("pdftotext") is not None
    return {
        "pdfplumber": has_pdfplumber,
        "pypdf": has_pypdf,
        "pikepdf+pdftotext": has_pikepdf and has_pdftotext,
        "pdftotext": has_pdftotext,
    }


def select_engine(backends: dict[str, bool] | None = None) -> str | None:
    avail = backends if backends is not None else detect_backends()
    for candidate in ("pdfplumber", "pypdf", "pikepdf+pdftotext", "pdftotext"):
        if avail.get(candidate):
            return candidate
    return None


def _unavailable_payload(backends: dict[str, bool]) -> dict[str, Any]:
    missing = [name for name in ("pdfplumber", "pypdf", "pdftotext") if not backends.get(name)]
    if not backends.get("pikepdf+pdftotext") and importlib.util.find_spec("pikepdf") is None:
        missing.insert(2, "pikepdf")
    return {
        "status": "UNAVAILABLE",
        "missing": missing,
        "error": "No supported offline PDF extraction backend is available (need pdfplumber, pypdf, pikepdf+pdftotext, or pdftotext).",
    }


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _extract_bates(pages: list[dict[str, Any]]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for page in pages:
        for match in BATES_RE.findall(page.get("text", "")):
            if match not in seen:
                seen.add(match)
                ordered.append(match)
    return ordered


def _clean_metadata(raw: dict[str, Any] | None) -> dict[str, str]:
    if not raw:
        return {}
    cleaned: dict[str, str] = {}
    for key, val in raw.items():
        if val is None:
            continue
        k = str(key).lstrip("/")
        v = str(val).strip()
        if k and v:
            cleaned[k] = v
    return cleaned


def _extract_with_pdfplumber(path: Path, max_pages: int | None) -> tuple[list[dict[str, Any]], dict[str, str], int]:
    pdfplumber = _try_import("pdfplumber")
    pages: list[dict[str, Any]] = []
    with pdfplumber.open(str(path)) as pdf:
        total_pages = len(pdf.pages)
        metadata = _clean_metadata(getattr(pdf, "metadata", None))
        limit = total_pages if max_pages is None else min(total_pages, max_pages)
        for idx in range(limit):
            text = pdf.pages[idx].extract_text() or ""
            pages.append({"page": idx + 1, "char_count": len(text), "text": text})
    return pages, metadata, total_pages


def _extract_with_pypdf(path: Path, max_pages: int | None) -> tuple[list[dict[str, Any]], dict[str, str], int]:
    pypdf = _try_import("pypdf")
    reader = pypdf.PdfReader(str(path))
    total_pages = len(reader.pages)
    metadata = _clean_metadata(dict(reader.metadata or {}))
    limit = total_pages if max_pages is None else min(total_pages, max_pages)
    pages: list[dict[str, Any]] = []
    for idx in range(limit):
        text = reader.pages[idx].extract_text() or ""
        pages.append({"page": idx + 1, "char_count": len(text), "text": text})
    return pages, metadata, total_pages


def _run_pdftotext(path: Path, max_pages: int | None) -> list[dict[str, Any]]:
    cmd = ["pdftotext"]
    if max_pages is not None:
        cmd.extend(["-f", "1", "-l", str(max_pages)])
    cmd.extend(["--", str(path), "-"])
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"pdftotext failed for {path}: {proc.stderr.strip()}")
    raw = proc.stdout
    chunks = raw[:-1].split("\x0c") if raw.endswith("\x0c") else raw.split("\x0c")
    if max_pages is not None:
        chunks = chunks[:max_pages]
    return [
        {"page": idx + 1, "char_count": len(chunk), "text": chunk}
        for idx, chunk in enumerate(chunks)
    ]


def _extract_with_pikepdf_and_pdftotext(
    path: Path, max_pages: int | None
) -> tuple[list[dict[str, Any]], dict[str, str], int]:
    pikepdf = _try_import("pikepdf")
    with pikepdf.open(str(path)) as pdf:
        total_pages = len(pdf.pages)
        metadata = _clean_metadata(dict(pdf.docinfo))
    pages = _run_pdftotext(path, max_pages)
    return pages, metadata, total_pages


def _pdfinfo_metadata(path: Path) -> tuple[dict[str, str], int | None]:
    if shutil.which("pdfinfo") is None:
        return {}, None
    proc = subprocess.run(["pdfinfo", "--", str(path)], capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        return {}, None
    meta: dict[str, str] = {}
    total_pages: int | None = None
    for line in proc.stdout.splitlines():
        if ":" not in line:
            continue
        key, val = line.split(":", 1)
        k = key.strip()
        v = val.strip()
        if k == "Pages" and v.isdigit():
            total_pages = int(v)
        elif k in ("Title", "Author", "Subject", "Creator", "Producer", "CreationDate", "ModDate") and v:
            meta[k] = v
    return meta, total_pages


def _extract_with_pdftotext(path: Path, max_pages: int | None) -> tuple[list[dict[str, Any]], dict[str, str], int]:
    pages = _run_pdftotext(path, max_pages)
    metadata, info_pages = _pdfinfo_metadata(path)
    total_pages = info_pages if info_pages is not None else len(pages)
    return pages, metadata, total_pages


def collect_pdf_paths(inputs: list[Path]) -> list[Path]:
    found: list[Path] = []
    for item in inputs:
        if item.is_dir():
            pdfs = sorted(p for p in item.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf")
            found.extend(pdfs)
        elif item.is_file():
            found.append(item)
        else:
            raise FileNotFoundError(f"input path not found: {item}")
    return found


def extract_bundle(
    inputs: list[Path],
    *,
    max_pages: int | None = None,
) -> dict[str, Any]:
    if max_pages is not None and max_pages < 1:
        raise ValueError("--max-pages must be a positive integer")
    backends = detect_backends()
    engine = select_engine(backends)
    if engine is None:
        return _unavailable_payload(backends)

    pdf_paths = collect_pdf_paths(inputs)
    if not pdf_paths:
        raise ValueError("no PDF files found in supplied inputs")

    extractors = {
        "pdfplumber": _extract_with_pdfplumber,
        "pypdf": _extract_with_pypdf,
        "pikepdf+pdftotext": _extract_with_pikepdf_and_pdftotext,
        "pdftotext": _extract_with_pdftotext,
    }
    extractor = extractors[engine]

    documents: list[dict[str, Any]] = []
    for pdf_path in pdf_paths:
        pages, metadata, total_pages = extractor(pdf_path, max_pages)
        documents.append(
            {
                "path": str(pdf_path),
                "filename": pdf_path.name,
                "sha256": _file_sha256(pdf_path),
                "size_bytes": pdf_path.stat().st_size,
                "page_count": total_pages,
                "metadata": metadata,
                "bates_ids": _extract_bates(pages),
                "pages": pages,
            }
        )

    return {
        "status": "OK",
        "engine": engine,
        "document_count": len(documents),
        "documents": documents,
    }


def check_capabilities() -> dict[str, Any]:
    backends = detect_backends()
    engine = select_engine(backends)
    if engine is None:
        return _unavailable_payload(backends)
    return {
        "status": "OK",
        "engine": engine,
        "backends": backends,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extract text, metadata, SHA-256 hashes, and Bates/exhibit IDs from PDF files offline."
    )
    parser.add_argument("inputs", nargs="*", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--max-pages", type=int, default=None)
    parser.add_argument("--check-capabilities", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.check_capabilities:
        result = check_capabilities()
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "OK" else 2

    if not args.inputs:
        print(
            json.dumps({"status": "error", "message": "at least one PDF file or directory is required"}, indent=2),
            file=sys.stderr,
        )
        return 1

    try:
        result = extract_bundle(args.inputs, max_pages=args.max_pages)
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1

    serialized = json.dumps(result, indent=2)
    if result["status"] == "UNAVAILABLE":
        print(serialized)
        return 2

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
