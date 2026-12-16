#!/usr/bin/env python3

from __future__ import annotations

import argparse
import glob
import importlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any


def _find_soffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def _find_pdftoppm() -> str | None:
    return shutil.which("pdftoppm")


def _try_import_pdf2image() -> Any:
    try:
        return importlib.import_module("pdf2image")
    except ImportError:
        return None


def detect_capabilities() -> dict[str, Any]:
    soffice = _find_soffice()
    pdftoppm = _find_pdftoppm()
    has_pdf2image = _try_import_pdf2image() is not None
    missing: list[str] = []
    if not soffice:
        missing.append("soffice")
    if not pdftoppm and not has_pdf2image:
        missing.append("pdftoppm")
        missing.append("pdf2image")
    return {
        "soffice": soffice,
        "pdftoppm": pdftoppm,
        "pdf2image": has_pdf2image,
        "missing": missing,
    }


def _unavailable_payload(missing: list[str]) -> dict[str, Any]:
    return {
        "status": "UNAVAILABLE",
        "missing": missing,
        "error": f"Required offline rendering tools are missing: {', '.join(missing)}.",
    }


def check_capabilities() -> dict[str, Any]:
    caps = detect_capabilities()
    if caps["missing"]:
        return _unavailable_payload(caps["missing"])
    return {
        "status": "OK",
        "capabilities": {
            "soffice": bool(caps["soffice"]),
            "pdftoppm": bool(caps["pdftoppm"]),
            "pdf2image": bool(caps["pdf2image"]),
        },
    }


def render_preview(
    input_path: Path,
    output_dir: Path,
    *,
    dpi: int = 150,
    max_pages: int = 20,
) -> dict[str, Any]:
    if dpi < 36 or dpi > 600:
        raise ValueError("--dpi must be between 36 and 600")
    if max_pages < 1:
        raise ValueError("--max-pages must be a positive integer")

    caps = detect_capabilities()
    if caps["missing"]:
        return _unavailable_payload(caps["missing"])

    if not input_path.is_file():
        raise FileNotFoundError(f"input .docx not found: {input_path}")

    output_dir.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem
    pdf_path = output_dir / f"{stem}.pdf"

    with tempfile.TemporaryDirectory() as profile_dir:
        profile_uri = Path(profile_dir).resolve().as_uri()
        conv = subprocess.run(
            [
                str(caps["soffice"]),
                "--headless",
                f"-env:UserInstallation={profile_uri}",
                "--convert-to",
                "pdf",
                "--outdir",
                str(output_dir),
                str(input_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
    if conv.returncode != 0 or not pdf_path.is_file():
        raise RuntimeError(f"soffice PDF conversion failed: {conv.stderr.strip() or conv.stdout.strip()}")

    escaped_stem = glob.escape(stem)
    for stale in output_dir.glob(f"{escaped_stem}-page*.png"):
        stale.unlink()

    if caps["pdftoppm"]:
        prefix = output_dir / f"{stem}-page"
        render = subprocess.run(
            [
                str(caps["pdftoppm"]),
                "-png",
                "-r",
                str(dpi),
                "-f",
                "1",
                "-l",
                str(max_pages),
                "--",
                str(pdf_path),
                str(prefix),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if render.returncode != 0:
            raise RuntimeError(f"pdftoppm rendering failed: {render.stderr.strip()}")
        images = [str(p) for p in sorted(output_dir.glob(f"{escaped_stem}-page*.png"))]
    else:
        pdf2image = _try_import_pdf2image()
        pil_pages = pdf2image.convert_from_path(
            str(pdf_path),
            dpi=dpi,
            first_page=1,
            last_page=max_pages,
        )
        images = []
        for idx, img in enumerate(pil_pages, start=1):
            out_img = output_dir / f"{stem}-page-{idx:02d}.png"
            img.save(out_img, "PNG")
            images.append(str(out_img))

    return {
        "status": "OK",
        "input": str(input_path),
        "pdf": str(pdf_path),
        "page_count": len(images),
        "images": images,
        "docx_bytes": input_path.stat().st_size,
        "pdf_bytes": pdf_path.stat().st_size,
    }


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Render a Word (.docx) document to PDF and PNG page previews offline for visual QA."
    )
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--dpi", type=int, default=150)
    parser.add_argument("--max-pages", type=int, default=20)
    parser.add_argument("--check-capabilities", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.check_capabilities:
        result = check_capabilities()
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "OK" else 2

    if not args.input or not args.output_dir:
        print(
            json.dumps({"status": "error", "message": "--input and --output-dir are required unless --check-capabilities is set"}, indent=2),
            file=sys.stderr,
        )
        return 1

    try:
        result = render_preview(args.input, args.output_dir, dpi=args.dpi, max_pages=args.max_pages)
    except Exception as exc:
        print(json.dumps({"status": "error", "message": str(exc)}, indent=2), file=sys.stderr)
        return 1

    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "OK" else 2


if __name__ == "__main__":
    raise SystemExit(main())
