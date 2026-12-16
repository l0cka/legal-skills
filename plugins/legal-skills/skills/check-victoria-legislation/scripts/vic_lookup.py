#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any

BASE_URL = "https://www.legislation.vic.gov.au"
SLUG = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
VERSION = re.compile(r"^\d{1,4}$")
KINDS = ("acts", "statutory-rules")
COLLECTIONS = ("in-force", "as-made")


class LookupInputError(ValueError):
    pass


def validate_slug(value: str) -> str:
    normalized = value.strip().lower()
    if not SLUG.fullmatch(normalized):
        raise LookupInputError(
            "slug must be lowercase hyphenated words, for example interpretation-legislation-act-1984"
        )
    return normalized


def validate_version(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip()
    if not VERSION.fullmatch(normalized):
        raise LookupInputError("--version must be a numeric authorised version number, for example 134 or 003")
    return normalized.zfill(3) if len(normalized) < 3 else normalized


def build_urls(
    slug: str,
    kind: str,
    collection: str = "in-force",
    version: str | None = None,
) -> dict[str, Any]:
    slug = validate_slug(slug)
    if kind not in KINDS:
        raise LookupInputError("kind must be acts or statutory-rules")
    if collection not in COLLECTIONS:
        raise LookupInputError("collection must be in-force or as-made")
    formatted_version = validate_version(version)
    if formatted_version is not None and collection != "in-force":
        raise LookupInputError("--version is only supported for the in-force collection")

    title_page = f"{BASE_URL}/{collection}/{kind}/{slug}"
    version_page = f"{title_page}/{formatted_version}" if formatted_version is not None else None
    warning = (
        "Generated URLs do not establish title identity, authorised version selection, "
        "commencement or currency. Inspect the official pages on legislation.vic.gov.au."
    )
    result: dict[str, Any] = {
        "slug": slug,
        "kind": kind,
        "collection": collection,
        "titlePage": title_page,
        "searchPage": f"{BASE_URL}/search",
        "warning": warning,
    }
    if version_page is not None:
        result["version"] = formatted_version
        result["versionPage"] = version_page
    return result


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        description="Build official legislation.vic.gov.au navigation URLs offline without asserting they resolve."
    )
    subparsers = root.add_subparsers(dest="command", required=True)
    urls = subparsers.add_parser("urls", help="generate official URLs")
    urls.add_argument("slug")
    urls.add_argument("--kind", required=True, choices=KINDS)
    urls.add_argument("--collection", default="in-force", choices=COLLECTIONS)
    urls.add_argument("--version")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "urls":
            result = build_urls(args.slug, args.kind, args.collection, args.version)
        else:
            raise LookupInputError(f"unsupported command: {args.command}")
    except LookupInputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
