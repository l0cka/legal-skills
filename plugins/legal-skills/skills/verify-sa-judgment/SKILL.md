---
name: verify-sa-judgment
description: Verify a South Australian court or tribunal decision at courts.sa.gov.au (SASC, SASCA, SADC, SACAT, SASR). Use via `$route-case-citation`. For WA use `$verify-wa-judgment`. Not for case treatment.
---

# Verify South Australia Judgment

## Scope

Verify that a cited South Australian court or tribunal decision exists at the
Courts Administration Authority of South Australia website, resolving
medium-neutral South Australian citations and South Australian State Reports
(`SASR`) references to the published decision and recording provenance. Use
when the citation is already known to be a South Australian citation
(`$route-case-citation` sends SA citations here) and a user asks whether it is
genuine, what case an SA citation refers to, or to check SA authorities in a
document for fabrication. Do not use for other jurisdictions, subsequent
treatment, case summaries or legal advice.

Use `courts.sa.gov.au` (operated by the Courts Administration Authority of
South Australia) as the controlling official source, and `sacat.sa.gov.au`
where directed for SACAT decisions. Produce a provenance record, not a bare
assertion that a case "exists".

Online judgment holdings vary by court and year, so inspect the stated coverage
on the court site before treating an absence as `NOT FOUND`.

Read [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
before verifying. It defines the outcome semantics, access rules and
restriction handling.

For WA use `$verify-wa-judgment`.

## Workflow

1. Fix the scope.
   - Accept medium-neutral South Australian citations (`SASC`, `SASCA`,
     `SASCFC`, `SADC`, `SACAT`), South Australian State Reports (`SASR`)
     citations and South Australian case names.
   - Return `OUTSIDE SCOPE` for other jurisdictions, treatment analysis or
     advice.
2. Resolve the citation at the official publisher.
   - Search judgments at `https://www.courts.sa.gov.au/judgments/` (or
     `https://www.sacat.sa.gov.au/` for `SACAT`) by medium-neutral citation
     first, then by distinctive case name terms if the citation search does not
     resolve.
   - For an `SASR` citation, resolve to the medium-neutral citation through the
     official site before concluding anything. If an older reported decision is
     outside online holdings, return `UNVERIFIABLE` and direct the practitioner
     to an authorised report service.
   - Make one targeted lookup per citation; never crawl or bulk-download
     listings, and never attempt to bypass any bot challenge.
3. Confirm identity.
   - Match the medium-neutral citation, case name, court or tribunal, judgment
     date and action or file number as published, and record the exact URL
     inspected.
   - Treat a supplied case name or date that differs materially from the
     published record as a qualification, and specify what differs.
4. Check restrictions before reproducing anything.
   - Look for suppression orders, statutory non-publication notations or
     pseudonymised party names. Preserve any found verbatim and treat them as
     qualifications.
5. Report using the result contract.

## Result contract

Lead with one status: `VERIFIED`, `VERIFIED WITH QUALIFICATIONS`,
`UNVERIFIABLE`, `NOT FOUND` or `OUTSIDE SCOPE`, as defined in the shared
method. `NOT FOUND` means the official database was searched by citation and
case name inside its published coverage and contains no matching decision.
Report it as a fabrication flag for human confirmation, never as an accusation.

```text
Requested check: <citation or case name as supplied>
Jurisdiction: South Australia, Australia
Citation type: <medium-neutral / reported / case name>
Official case name: <as published, or not established>
Medium-neutral citation: <[YEAR] COURT N, or not established>
Court or tribunal: <as published, or not established>
Decision date: <YYYY-MM-DD as published, or not established>
Coverage note: <inside online coverage / possible pre-coverage decision>
Restrictions: <none observed / notation preserved verbatim>
Official sources: <exact courts.sa.gov.au or sacat.sa.gov.au URLs actually inspected>
Checked: <date and Australia/Adelaide timezone>
Limitations and review: <what remains unverified and the human-review point>
```

## Fail closed

Return `UNVERIFIABLE`, not `NOT FOUND`, when the site is unreachable, does not
render search results for the client in use, the citation predates online
coverage for that court, or an `SASR` citation cannot be resolved to a
medium-neutral form. Return `NOT FOUND` only after both a citation search and a
case-name search inside published coverage returned no match. Never infer
existence from an aggregator, secondary source or model memory.
