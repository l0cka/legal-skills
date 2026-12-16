---
name: verify-tribunal-judgment
description: Verify a Commonwealth tribunal decision at its official site - Fair Work Commission (FWC, FWCFB, FWCA) or ART (ARTA). Use via `$route-case-citation`. For courts use `$verify-federal-judgment`.
---

# Verify Commonwealth Tribunal Judgment

## Scope

Verify that a cited Commonwealth tribunal decision exists at the tribunal's own
official website — the Fair Work Commission (`fwc.gov.au`) or the
Administrative Review Tribunal (`art.gov.au`) — and record its provenance. Use
when the citation is already known to be a Fair Work Commission (`FWC`,
`FWCFB`, `FWCA`), Administrative Review Tribunal (`ARTA`) or legacy
Administrative Appeals Tribunal (`AATA`) citation (`$route-case-citation` sends
these citations here) and a user asks whether it is genuine or checks a draft
for fabricated tribunal authorities. Do not use for courts (use
`$verify-federal-judgment` or `$verify-hca-judgment`), state tribunals,
subsequent treatment, case summaries or legal advice.

Use `fwc.gov.au` as the controlling source for Fair Work Commission decisions
and `art.gov.au` as the controlling source for Administrative Review Tribunal
decisions. Produce a provenance record, not a bare assertion that a decision
"exists".

Legacy `AATA` decisions were issued by the former Administrative Appeals
Tribunal (abolished on 14 October 2024 on commencement of the ART); only a
subset of decisions may be published on `art.gov.au`, and many historical AAT
decisions sit only on AustLII. Treat unlocated `AATA` decisions as
`UNVERIFIABLE` unless verified on an official tribunal site.

Read [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
before verifying. It defines the outcome semantics, access rules and
restriction handling.

For courts use `$verify-federal-judgment`.

## Workflow

1. Fix the scope.
   - Accept Fair Work Commission (`FWC`, `FWCFB`, `FWCA`), Administrative
     Review Tribunal (`ARTA`) and legacy Administrative Appeals Tribunal
     (`AATA`) medium-neutral citations and case names.
   - Return `OUTSIDE SCOPE` for courts, State or Territory tribunals,
     treatment analysis or advice.
2. Resolve the citation at the official publisher.
   - For `FWC`, `FWCFB` and `FWCA`, search `https://www.fwc.gov.au/document-search`
     by medium-neutral citation first, then by party or matter name if needed.
   - For `ARTA` (and `AATA` where hosted), search `https://www.art.gov.au/decisions`
     by medium-neutral citation first, then by party name or pseudonym.
   - Make one targeted lookup per citation; never crawl or bulk-download
     listings, and never attempt to bypass any bot challenge.
3. Confirm identity.
   - Match the medium-neutral citation, matter or party name, member or bench
     (Full Bench vs single member), matter number and decision date as
     published, and record the exact URL inspected.
   - Treat a supplied party name, bench designation or decision date that
     differs materially from the published record as a qualification, and state
     which field differs.
4. Check restrictions before reproducing anything.
   - Inspect for confidentiality, non-publication or statutory anonymisation
     notations (especially in protection-visa, child-support, NDIS, social
     security and Fair Work stop-bullying/sexual-harassment matters). Preserve
     pseudonyms verbatim and treat any restriction notation as a qualification.
5. Report using the result contract.

## Result contract

Lead with one status: `VERIFIED`, `VERIFIED WITH QUALIFICATIONS`,
`UNVERIFIABLE`, `NOT FOUND` or `OUTSIDE SCOPE`, as defined in the shared
method. `NOT FOUND` means the tribunal's official search was queried by both
citation and party name inside its published collection and returned no match.
Report it as a fabrication flag for human confirmation, never as an accusation.

```text
Requested check: <citation or case name as supplied>
Jurisdiction: Commonwealth of Australia
Citation type: <medium-neutral / case name>
Official case name: <as published, or not established>
Medium-neutral citation: <[YEAR] TRIBUNAL N, or not established>
Tribunal: <Fair Work Commission / Administrative Review Tribunal, or not established>
Decision date: <YYYY-MM-DD as published, or not established>
Coverage note: <inside official site coverage / legacy AATA or unpublished decision>
Restrictions: <none observed / anonymisation or notation preserved verbatim>
Official sources: <exact fwc.gov.au or art.gov.au URLs actually inspected>
Checked: <date and Australian timezone>
Limitations and review: <what remains unverified and the human-review point>
```

## Fail closed

Return `UNVERIFIABLE`, not `NOT FOUND`, when the tribunal site is unreachable,
fails to render dynamic search results for the client in use, or the citation
is a legacy `AATA` or non-published decision outside the site's published
collection. Return `NOT FOUND` only after both a citation search and a
party-name search inside the published collection returned no match. Never
infer existence from an aggregator, secondary source or model memory.
