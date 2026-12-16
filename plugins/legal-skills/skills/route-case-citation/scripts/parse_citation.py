#!/usr/bin/env python3

from __future__ import annotations

import argparse
import json
import re
import sys

NEUTRAL = re.compile(
    r"\[(?P<year>1[89]\d\d|20\d\d)\]\s+(?P<court>[A-Za-z][A-Za-z0-9]*[A-Za-z]|[A-Za-z]+)\s+(?P<number>\d+)"
)
REPORTED = re.compile(
    r"\((?P<year>1[89]\d\d|20\d\d)\)\s+(?P<volume>\d+)\s+(?P<series>[A-Z][A-Za-z ]*?)\s+(?P<page>\d+)"
)

COURTS: dict[str, tuple[str, str, str | None]] = {
    "HCA": ("High Court of Australia", "Commonwealth", "verify-hca-judgment"),
    "FCA": ("Federal Court of Australia", "Commonwealth", "verify-federal-judgment"),
    "FCAFC": ("Federal Court of Australia, Full Court", "Commonwealth", "verify-federal-judgment"),
    "FEDCFAMC1A": (
        "Federal Circuit and Family Court (Division 1), Appellate",
        "Commonwealth",
        "verify-federal-judgment",
    ),
    "FEDCFAMC1F": (
        "Federal Circuit and Family Court (Division 1)",
        "Commonwealth",
        "verify-federal-judgment",
    ),
    "FEDCFAMC2F": (
        "Federal Circuit and Family Court (Division 2), Family",
        "Commonwealth",
        "verify-federal-judgment",
    ),
    "FEDCFAMC2G": (
        "Federal Circuit and Family Court (Division 2), General",
        "Commonwealth",
        "verify-federal-judgment",
    ),
    "FCCA": ("Federal Circuit Court of Australia (historical)", "Commonwealth", "verify-federal-judgment"),
    "FAMCA": ("Family Court of Australia (historical)", "Commonwealth", "verify-federal-judgment"),
    "FAMCAFC": (
        "Family Court of Australia, Full Court (historical)",
        "Commonwealth",
        "verify-federal-judgment",
    ),
    "FWC": ("Fair Work Commission", "Commonwealth", "verify-tribunal-judgment"),
    "FWCFB": ("Fair Work Commission, Full Bench", "Commonwealth", "verify-tribunal-judgment"),
    "FWCA": ("Fair Work Commission (Enterprise Agreements)", "Commonwealth", "verify-tribunal-judgment"),
    "ARTA": ("Administrative Review Tribunal of Australia", "Commonwealth", "verify-tribunal-judgment"),
    "AATA": ("Administrative Appeals Tribunal (historical)", "Commonwealth", "verify-tribunal-judgment"),
    "ATP": ("Takeovers Panel", "Commonwealth", None),
    "NSWSC": ("Supreme Court of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWCA": ("Court of Appeal of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWCCA": ("Court of Criminal Appeal of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWDC": ("District Court of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWLC": ("Local Court of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWLEC": (
        "Land and Environment Court of New South Wales",
        "New South Wales",
        "verify-nsw-judgment",
    ),
    "NSWIC": ("Industrial Court of New South Wales", "New South Wales", "verify-nsw-judgment"),
    "NSWCATAP": ("NSW Civil and Administrative Tribunal, Appeal Panel", "New South Wales", "verify-nsw-judgment"),
    "NSWCATAD": (
        "NSW Civil and Administrative Tribunal, Administrative and Equal Opportunity",
        "New South Wales",
        "verify-nsw-judgment",
    ),
    "VSC": ("Supreme Court of Victoria", "Victoria", None),
    "VSCA": ("Court of Appeal of Victoria", "Victoria", None),
    "VCC": ("County Court of Victoria", "Victoria", None),
    "VCAT": ("Victorian Civil and Administrative Tribunal", "Victoria", None),
    "VMC": ("Magistrates' Court of Victoria", "Victoria", None),
    "QSC": ("Supreme Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QSCPR": ("Supreme Court of Queensland, Pre-Trial Rulings", "Queensland", "verify-qld-judgment"),
    "QCA": ("Court of Appeal of Queensland", "Queensland", "verify-qld-judgment"),
    "QDC": ("District Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QMC": ("Magistrates Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QCAT": ("Queensland Civil and Administrative Tribunal", "Queensland", "verify-qld-judgment"),
    "QCATA": ("Queensland Civil and Administrative Tribunal, Appeals", "Queensland", "verify-qld-judgment"),
    "QPEC": ("Planning and Environment Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QLC": ("Land Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QLAC": ("Land Appeal Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QIRC": ("Queensland Industrial Relations Commission", "Queensland", "verify-qld-judgment"),
    "ICQ": ("Industrial Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QCHC": ("Childrens Court of Queensland", "Queensland", "verify-qld-judgment"),
    "QMHC": ("Mental Health Court of Queensland", "Queensland", "verify-qld-judgment"),
    "WASC": ("Supreme Court of Western Australia", "Western Australia", "verify-wa-judgment"),
    "WASCA": ("Court of Appeal of Western Australia", "Western Australia", "verify-wa-judgment"),
    "WADC": ("District Court of Western Australia", "Western Australia", "verify-wa-judgment"),
    "WASAT": ("State Administrative Tribunal of Western Australia", "Western Australia", "verify-wa-judgment"),
    "SASC": ("Supreme Court of South Australia", "South Australia", "verify-sa-judgment"),
    "SASCA": ("Court of Appeal of South Australia", "South Australia", "verify-sa-judgment"),
    "SASCFC": (
        "Full Court of the Supreme Court of South Australia (historical)",
        "South Australia",
        "verify-sa-judgment",
    ),
    "SADC": ("District Court of South Australia", "South Australia", "verify-sa-judgment"),
    "SACAT": ("South Australian Civil and Administrative Tribunal", "South Australia", "verify-sa-judgment"),
    "TASSC": ("Supreme Court of Tasmania", "Tasmania", None),
    "TASFC": ("Full Court of the Supreme Court of Tasmania", "Tasmania", None),
    "ACTSC": ("Supreme Court of the Australian Capital Territory", "Australian Capital Territory", None),
    "ACTCA": ("Court of Appeal of the Australian Capital Territory", "Australian Capital Territory", None),
    "ACTMC": ("Magistrates Court of the Australian Capital Territory", "Australian Capital Territory", None),
    "ACAT": ("ACT Civil and Administrative Tribunal", "Australian Capital Territory", None),
    "NTSC": ("Supreme Court of the Northern Territory", "Northern Territory", None),
    "NTCA": ("Court of Appeal of the Northern Territory", "Northern Territory", None),
}

MANUAL_SOURCES: dict[str, str] = {
    "VSC": "https://www.supremecourt.vic.gov.au/court-decisions/judgments-and-sentences",
    "VSCA": "https://www.supremecourt.vic.gov.au/court-decisions/judgments-and-sentences",
    "VCC": "https://www.countycourt.vic.gov.au/going-court/judgments",
    "VCAT": "https://www.vcat.vic.gov.au/the-vcat-process/decisions",
    "VMC": "https://www.mcv.vic.gov.au/",
    "TASSC": "https://www.supremecourt.tas.gov.au/judgments/",
    "TASFC": "https://www.supremecourt.tas.gov.au/judgments/",
    "ACTSC": "https://www.courts.act.gov.au/supreme/judgments",
    "ACTCA": "https://www.courts.act.gov.au/supreme/judgments",
    "ACTMC": "https://www.courts.act.gov.au/magistrates/decisions",
    "ACAT": "https://www.acat.act.gov.au/decisions",
    "NTSC": "https://supremecourt.nt.gov.au/judgments",
    "NTCA": "https://supremecourt.nt.gov.au/judgments",
    "ATP": "https://www.takeovers.gov.au/reasons-for-decisions",
}

SERIES: dict[str, tuple[str, str | None]] = {
    "CLR": ("Commonwealth Law Reports", "verify-hca-judgment"),
    "ALJR": ("Australian Law Journal Reports", "verify-hca-judgment"),
    "FCR": ("Federal Court Reports", "verify-federal-judgment"),
    "NSWLR": ("New South Wales Law Reports", "verify-nsw-judgment"),
    "QDR": ("Queensland Reports", "verify-qld-judgment"),
    "WAR": ("Western Australian Reports", "verify-wa-judgment"),
    "SASR": ("South Australian State Reports", "verify-sa-judgment"),
    "VR": ("Victorian Reports", None),
    "TASR": ("Tasmanian Reports", None),
    "ACTR": ("Australian Capital Territory Reports", None),
    "NTR": ("Northern Territory Reports", None),
}

SERIES_MANUAL_SOURCES: dict[str, str] = {
    "VR": "https://www.supremecourt.vic.gov.au/court-decisions/judgments-and-sentences",
    "TASR": "https://www.supremecourt.tas.gov.au/judgments/",
    "ACTR": "https://www.courts.act.gov.au/supreme/judgments",
    "NTR": "https://supremecourt.nt.gov.au/judgments",
}


def matched_int(match: re.Match[str], group: str) -> int:
    try:
        return int(match.group(group))
    except (IndexError, ValueError) as exc:
        raise ValueError(f"invalid numeric citation group {group!r}") from exc


def parse(text: str) -> dict[str, object]:
    neutral = NEUTRAL.search(text)
    if neutral:
        court_id = neutral.group("court").upper()
        court = COURTS.get(court_id)
        record: dict[str, object] = {
            "input": text.strip(),
            "citation_type": "medium-neutral",
            "year": matched_int(neutral, "year"),
            "court_id": neutral.group("court"),
            "number": matched_int(neutral, "number"),
        }
        if court is None:
            record["route"] = None
            record["note"] = f"unrecognised court identifier {court_id!r}"
        else:
            name, jurisdiction, skill = court
            record["court"] = name
            record["jurisdiction"] = jurisdiction
            record["route"] = skill
            if skill is None:
                record["note"] = f"{name} is recognised but not yet supported by a verification skill"
                if court_id in MANUAL_SOURCES:
                    record["manual_source"] = MANUAL_SOURCES[court_id]
        return record

    reported = REPORTED.search(text)
    if reported:
        series_id = reported.group("series").strip().upper().replace(" ", "")
        series = SERIES.get(series_id)
        record = {
            "input": text.strip(),
            "citation_type": "reported",
            "year": matched_int(reported, "year"),
            "volume": matched_int(reported, "volume"),
            "series_id": reported.group("series").strip(),
            "page": matched_int(reported, "page"),
        }
        if series is None:
            record["route"] = None
            record["note"] = "unrecognised report series; resolve to a medium-neutral citation before verification"
        else:
            name, skill = series
            record["series"] = name
            record["route"] = skill
            if skill is None:
                record["note"] = (
                    f"{name} is recognised but not yet supported by a verification skill; "
                    "verify manually through the court or an authorised report service"
                )
                if series_id in SERIES_MANUAL_SOURCES:
                    record["manual_source"] = SERIES_MANUAL_SOURCES[series_id]
            else:
                record["note"] = (
                    "reported citation: resolve to a medium-neutral citation at the "
                    "official publisher before treating the decision as verified"
                )
        return record

    return {
        "input": text.strip(),
        "citation_type": "unknown",
        "route": None,
        "note": "no medium-neutral or reported citation found; search the court publisher by case name",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Parse an Australian case citation and report its official verification route."
    )
    parser.add_argument("citation", nargs="+", help="citation text, for example '[2023] HCA 12'")
    args = parser.parse_args()
    records = [parse(citation) for citation in args.citation]
    json.dump(records if len(records) > 1 else records[0], sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
