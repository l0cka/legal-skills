---
name: verify-nsw-judgment
description: Verify a NSW court or tribunal decision on NSW Caselaw (NSWSC, NSWCA, NSWDC, NSWCAT, NSWLR). Use via `$route-case-citation`. For Qld use `$verify-qld-judgment`. Not for treatment.
---

# Verify NSW Judgment

## Scope

Verify that a cited New South Wales court or tribunal decision exists on the
official NSW Caselaw website, resolving medium-neutral NSW citations and NSWLR
references to the published decision while preserving restriction notations
and the Copyright in Judicial Decisions Notice 1995 conditions. Use when the
citation is already known to be a NSW court or tribunal citation
(route-case-citation sends NSW citations here) and a user asks whether it is
genuine, what case a NSW citation refers to, or to check NSW authorities in a
document for fabrication. Do not use for other jurisdictions, subsequent
treatment, case summaries or legal advice.

Use `caselaw.nsw.gov.au` as the controlling source. NSW Caselaw is the
official publisher for the Supreme Court, Court of Appeal, Court of Criminal
Appeal, Land and Environment Court, District Court, Local Court, NCAT and
other NSW courts and tribunals, with coverage from 1999 onward (earlier for
some courts). Produce a provenance record, not a bare assertion that a case
"exists".

Consult [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
for edge cases, access rules and restriction handling.

For Queensland use `$verify-qld-judgment`.

## Workflow

1. Fix the scope.
   - Accept medium-neutral NSW citations (`NSWSC`, `NSWCA`, `NSWCCA`,
     `NSWDC`, `NSWLC`, `NSWLEC`, `NSWCATAP`, `NSWCATAD` and other NSW
     identifiers), NSWLR reported citations, and NSW case names.
   - Return `OUTSIDE SCOPE` for other jurisdictions, treatment analysis or
     advice. Note that decisions before a court's NSW Caselaw coverage start
     may exist without being published there; that is an `UNVERIFIABLE`
     boundary, not `NOT FOUND`.
2. Resolve the citation at the official publisher.
   - Query `https://www.caselaw.nsw.gov.au/search/advanced` directly with GET
     (HEAD requests return 405 — do not probe unlisted paths) using `mnc` with
     square brackets URL-encoded (`%5B2024%5D+NSWCA+137`) AND the matching
     `courts` or `tribunals` identifier parameter:
     - `NSWCA`: `courts=54a634063004de94513d8278`
     - `NSWSC`: `courts=54a634063004de94513d8281`
     - `NSWCCA`: `courts=54a634063004de94513d8279`
     - `NSWDC`: `courts=54a634063004de94513d827c`
     - `NSWLC`: `courts=54a634063004de94513d8280`
     - `NSWLEC`: `courts=54a634063004de94513d8286&courts=54a634063004de94513d827f`
     - `NSWCATAP`: `tribunals=54a634063004de94513d828d`
     - `NSWCATCD`: `tribunals=54a634063004de94513d828b`
     - `NSWCATAD`: `tribunals=54a634063004de94513d8289`
     - `NSWCATOD`: `tribunals=54a634063004de94513d828a`
     - `NSWCATGD`: `tribunals=54a634063004de94513d828c`
     Example: `https://www.caselaw.nsw.gov.au/search/advanced?mnc=%5B2024%5D+NSWCA+137&courts=54a634063004de94513d8278`.
     For any unlisted NSW court or tribunal, fetch `/search/advanced` once to
     read its checkbox value. Never use a bare `mnc` parameter (returns 0
     results) and never use `/search?query=...` for negative checks (full-text
     search returns unrelated hits).
   - Read the `Displaying X - Y of Z` marker and `/decision/<id>` link directly
     from the response. When the `mnc` query returns `Displaying 1 - 0 of 0`,
     run one follow-up case-name check scoped to the same court/tribunal ID:
     `https://www.caselaw.nsw.gov.au/search/advanced?title=<distinctive-party>&courts=<id>`
     (keep the court filter so results stay small and need no pagination).
   - Make targeted lookups only; never crawl or bulk-download listings.
   - For an NSWLR citation, resolve to the medium-neutral citation through
     `/search/advanced` before concluding anything.
3. Confirm identity.
   - When a decision link `/decision/<id>` is found, fetch that page once and
     extract its metadata header fields (citation, case name, court, decision
     date, before, catchwords and Restrictions) in a single pass.
   - A direct fetch of a decision page returns the metadata header only —
     sufficient for existence and identity. The judgment body loads in a
     browser session; quote checks need the rendered page or the site's
     document download, not the bare HTML fetch.
   - Treat a supplied case name that differs materially from the published
     name as a qualification, and say which differs.
4. Respect the publisher's conditions.
   - The Copyright in Judicial Decisions Notice 1995 (NSW) permits
     reproduction conditioned on accuracy and proper context. Reproduce
     nothing inaccurately, and do not republish party names into contexts a
     search engine indexes.
   - Check the decision page for restriction, suppression or
     non-publication notations before quoting anything. Preserve any found
     and treat them as qualifications.
5. Report using the result contract.

## Result contract

Lead the response with the exact ALL-CAPS status token on its own line:
`VERIFIED`, `VERIFIED WITH QUALIFICATIONS`, `UNVERIFIABLE`, `NOT FOUND` or
`OUTSIDE SCOPE` (never lowercase "Verified"), as defined in the shared
method. `NOT FOUND` means NSW Caselaw was searched by citation and case name
within its coverage period and contains no matching decision — report it as
a fabrication flag for human confirmation, never as an accusation.

```text
Requested check: <citation or case name as supplied>
Jurisdiction: New South Wales, Australia
Citation type: <medium-neutral / reported / case name>
Official case name: <as published, or not established>
Medium-neutral citation: <[YEAR] COURT N, or not established>
Court or tribunal: <as published, or not established>
Decision date: <as published, or not established>
Coverage note: <inside NSW Caselaw coverage / possible pre-coverage decision>
Restrictions: <none observed / notation preserved verbatim>
Official sources: <exact caselaw.nsw.gov.au URLs actually inspected>
Checked: <date and Australian timezone>
Limitations and review: <what remains unverified and the human-review point>
```

## Fail closed

Return `UNVERIFIABLE`, not `NOT FOUND`, when NSW Caselaw is unreachable, the
search fails, the citation predates the court's coverage, or an NSWLR
citation cannot be resolved to a medium-neutral form. Return `NOT FOUND`
only after both a citation search and a case name search inside the coverage
period returned no match. Never infer existence from an aggregator,
secondary source or model memory.
