---
name: verify-wa-judgment
description: Verify a Western Australian court or tribunal decision at the WA eCourts Portal (WASC, WASCA, WADC, WASAT, WAR). Use via `$route-case-citation`. For NSW use `$verify-nsw-judgment`. Not for treatment.
---

# Verify Western Australia Judgment

## Scope

Verify that a cited Western Australian court or tribunal decision exists at the
eCourts Portal of Western Australia, resolving medium-neutral WA citations and
Western Australian Reports (`WAR`) references to the published decision and
recording provenance. Use when the citation is already known to be a Western
Australian citation (`$route-case-citation` sends WA citations here) and a user
asks whether it is genuine, what case a WA citation refers to, or to check WA
authorities in a document for fabrication. Do not use for other jurisdictions,
subsequent treatment, case summaries or legal advice.

Use `ecourts.justice.wa.gov.au` (operated by the Department of Justice for the
Courts of Western Australia) as the controlling official source, with
`supremecourt.wa.gov.au` where referenced for practice information. Produce a
provenance record, not a bare assertion that a case "exists".

Coverage differs by court and historical cutoff, so inspect the coverage and
search scope shown on the portal at the time of the check and never assume an
unlimited start year.

Read [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
before verifying. It defines the outcome semantics, access rules and
restriction handling.

For NSW use `$verify-nsw-judgment`.

## Workflow

1. Fix the scope.
   - Accept medium-neutral Western Australian citations (`WASC`, `WASCA`,
     `WADC`, `WASAT`), Western Australian Reports (`WAR`) citations and
     Western Australian case names.
   - Return `OUTSIDE SCOPE` for other jurisdictions, treatment analysis or
     advice.
2. Resolve the citation at the official publisher.
   - Search the Decisions database at
     `https://ecourts.justice.wa.gov.au/eCourtsPortal/Decisions/` by
     medium-neutral citation first, then by distinctive case name terms if the
     exact citation query does not resolve.
   - For a `WAR` citation, resolve to the medium-neutral citation through the
     official portal before concluding anything. If a pre-coverage reported
     decision cannot be resolved on the portal, return `UNVERIFIABLE` and
     direct the practitioner to an authorised report service.
   - Make one targeted lookup per citation; never crawl or bulk-download
     listings, and never attempt to bypass any bot or session challenge.
3. Confirm identity.
   - Match the medium-neutral citation, case name, issuing court or tribunal,
     decision date and file or matter number as published, and record the exact
     decision URL inspected.
   - Treat a supplied case name or decision date that differs materially from
     the published record as a qualification, and state which field differs.
4. Check restrictions before reproducing anything.
   - Look for suppression, non-publication, pseudonymisation or anonymisation
     notations on the decision page. Preserve any found and treat them as
     qualifications.
5. Report using the result contract.

## Result contract

Lead with one status: `VERIFIED`, `VERIFIED WITH QUALIFICATIONS`,
`UNVERIFIABLE`, `NOT FOUND` or `OUTSIDE SCOPE`, as defined in the shared
method. `NOT FOUND` means the portal was searched by citation and case name
inside its published coverage for that court and contains no matching decision.
Report it as a fabrication flag for human confirmation, never as an accusation.

```text
Requested check: <citation or case name as supplied>
Jurisdiction: Western Australia, Australia
Citation type: <medium-neutral / reported / case name>
Official case name: <as published, or not established>
Medium-neutral citation: <[YEAR] COURT N, or not established>
Court or tribunal: <as published, or not established>
Decision date: <YYYY-MM-DD as published, or not established>
Coverage note: <inside portal coverage / possible pre-coverage decision>
Restrictions: <none observed / notation preserved verbatim>
Official sources: <exact ecourts.justice.wa.gov.au URLs actually inspected>
Checked: <date and Australia/Perth timezone>
Limitations and review: <what remains unverified and the human-review point>
```

## Fail closed

Return `UNVERIFIABLE`, not `NOT FOUND`, when the portal is unreachable, blocks
or challenges the client in use, fails to render dynamic search results, the
citation predates the court's online coverage, or a `WAR` citation cannot be
resolved to a medium-neutral form. Return `NOT FOUND` only after both a
citation search and a case-name search inside published coverage returned no
match. Never infer existence from an aggregator, secondary source or model
memory.
