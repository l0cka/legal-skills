#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from typing import Any

BASE_URL = "https://www.legislation.qld.gov.au"
IDENTIFIER = re.compile(r"^(act|sl)-\d{4}-[0-9a-z]+$")
COLLECTIONS = ("inforce", "repealed")


class LookupInputError(ValueError):
    pass


def validate_identifier(value: str) -> str:
    normalized = value.strip().lower()
    if not IDENTIFIER.fullmatch(normalized):
        raise LookupInputError("identifier must look like act-1954-003 or sl-1999-0111")
    return normalized


def validate_as_at(value: str | None) -> str:
    if value is None:
        return "current"
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise LookupInputError("--as-at must be a real date in YYYY-MM-DD form") from exc
    if parsed.isoformat() != value:
        raise LookupInputError("--as-at must use exact YYYY-MM-DD form")
    return value


def build_urls(identifier: str, collection: str, as_at: str | None = None) -> dict[str, Any]:
    identifier = validate_identifier(identifier)
    if collection not in COLLECTIONS:
        raise LookupInputError("collection must be inforce or repealed")
    selector = validate_as_at(as_at)
    selected_collection = collection if selector == "current" else "inforce"
    current_status = f"{BASE_URL}/view/html/{collection}/current/{identifier}"
    selected_status = f"{BASE_URL}/view/html/{selected_collection}/{selector}/{identifier}"
    warning = (
        "Generated URLs do not establish identity, reprint selection, "
        "commencement or currency."
    )
    if selector != "current":
        warning += " An explicit-date inforce route does not prove the title operated on that date."
    warning += " Inspect the official pages on legislation.qld.gov.au."
    return {
        "identifier": identifier,
        "presentCollection": collection,
        "selectedVersionRouteCollection": selected_collection,
        "selector": selector,
        "currentTitlePage": current_status,
        "currentLegislativeHistory": f"{current_status}/lh",
        "statusPage": selected_status,
        "wholeHtml": f"{BASE_URL}/view/whole/html/{selected_collection}/{selector}/{identifier}",
        "wholePdf": f"{BASE_URL}/view/pdf/{selected_collection}/{selector}/{identifier}",
        "legislativeHistory": f"{selected_status}/lh",
        "warning": warning,
    }


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        description="Build official legislation.qld.gov.au navigation URLs offline without asserting they resolve."
    )
    subparsers = root.add_subparsers(dest="command", required=True)
    urls = subparsers.add_parser("urls", help="generate official URLs")
    urls.add_argument("identifier")
    urls.add_argument("--collection", required=True, choices=COLLECTIONS)
    urls.add_argument("--as-at")
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command == "urls":
            result = build_urls(args.identifier, args.collection, args.as_at)
        else:
            raise LookupInputError(f"unsupported command: {args.command}")
    except LookupInputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
