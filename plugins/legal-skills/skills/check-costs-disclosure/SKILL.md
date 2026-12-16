---
name: check-costs-disclosure
description: Review an Australian engagement letter or costs disclosure against Legal Profession Uniform Law (NSW, Vic, WA) s 174 hooks and flag non-LPUL states. For MSAs use `$review-commercial-agreement`. Never certifies compliance.
---

# Check Costs Disclosure

## Scope

Review a supplied Australian client engagement letter, costs agreement or
costs disclosure against the **Legal Profession Uniform Law** (`LPUL`, applied
in New South Wales, Victoria and Western Australia) disclosure and costs
agreement hooks (including Part 4.3, s 174 threshold tiers, ongoing update
duties, uplift-fee limits and third-party payer flags), and flag non-LPUL
jurisdictions (Queensland, South Australia, Tasmania, ACT and Northern
Territory) to their own Legal Profession Acts for official-source verification.
Do not use for general commercial supplier contracts (use
`$review-commercial-agreement`), fee disputes, costs assessments or final legal
advice.

Jurisdiction: Australian State and Territory legal-profession legislation
(LPUL in NSW, Victoria and WA; separate Legal Profession Acts in QLD, SA, TAS,
ACT and NT) plus Commonwealth ACL overlays where applicable. Snapshot:
2026-10-13, a currency limit requiring reverification at use. Verify every
Commonwealth citation on `legislation.gov.au` via
`$check-commonwealth-legislation` and every State/Territory provision via the
matching state legislation checker (`$check-nsw-legislation`,
`$check-victoria-legislation`, `$check-western-australia-legislation`,
`$check-queensland-legislation`, `$check-south-australia-legislation`,
`$check-tasmania-legislation`, `$check-act-legislation`,
`$check-northern-territory-legislation`). A qualified lawyer must review every
output before use.

Read the [source and control method](../../references/review-source-and-control-method.md)
first. All outputs carry `DRAFT - LAWYER REVIEW REQUIRED`.

For MSAs use `$review-commercial-agreement`.

## Workflow

1. Fix the engagement perimeter and assumptions.
   - Record the practising jurisdiction(s), client type (commercial/government
     client under LPUL s 170 vs non-commercial/consumer client), matter type
     (litigious vs non-litigious), estimated total legal costs excluding GST
     and disbursements, billing basis (time-based, fixed, conditional, uplift),
     and whether any third-party payer is involved.
   - Record stated assumptions clearly where any fact is omitted; never guess
     whether a client qualifies as a "commercial or government client" under
     LPUL s 170.
2. Route jurisdiction and verify current thresholds.
   - For **NSW, Victoria and WA** (LPUL jurisdictions): verify the current
     in-force LPUL Part 4.3 provisions (including ss 170, 174, 175, 176, 178,
     179–185 and the Legal Profession Uniform General Rules) via the matching
     state legislation checker to confirm current lower and higher disclosure
     thresholds (do not rely on cached dollar figures without verification).
   - For **QLD, SA, TAS, ACT and NT** (non-LPUL jurisdictions): flag that LPUL
     does not apply, route verification to the jurisdiction's own Legal
     Profession Act via its legislation checker, and mark LPUL-specific items
     as non-applicable.
3. Check the supplied document against core disclosure & agreement hooks.
   - Basis on which legal costs will be calculated and an estimate of total
     legal costs (or single-figure/range requirements where applicable).
   - Ongoing obligation to disclose any significant change to anything
     previously disclosed (LPUL s 174(1)(b)).
   - Client rights disclosure (negotiating a costs agreement, negotiating the
     billing method, receiving a bill and itemised bill, seeking assistance
     from the designated local regulatory authority / costs assessment).
   - Reasonable steps to satisfy that the client has understood and given
     consent to the proposed course of action and proposed costs (LPUL
     s 174(3)) — flag for practitioner process record.
   - Conditional costs agreements (cooling-off period, signature requirement,
     prohibition on uplift fees in non-litigious/excluded matters, maximum
     uplift cap verification) and prohibited contingency fee flags.
   - Cross-check unfair-contract-terms risk for small-business or consumer
     standard-form retainers via `$check-unfair-contract-terms` where
     applicable.
4. Report using the result contract.

## Result contract

Lead with `READY FOR HUMAN REVIEW`, `READY WITH QUALIFICATIONS`, `NOT READY` or
`OUTSIDE SCOPE`.

```text
DRAFT - LAWYER REVIEW REQUIRED
Engagement perimeter: <jurisdiction; client type (s 170 check); matter type; estimated costs; billing basis; assumptions>
Statutory regime verified: <LPUL / state Legal Profession Act provisions checked; official URLs; evidence state>
Disclosure & agreement checklist:
  | # | Requirement / Hook | Statutory basis | Document location | Status (present / gap / verify) | Action for responsible lawyer |
Commercial/government client & threshold flags: <s 170 exemption check; lower/higher threshold tier>
Process & record-keeping flags: <s 174(3) reasonable steps record; ongoing update triggers; third-party payer notices>
Human decision gate: <principal / responsible lawyer to confirm disclosure compliance before issuing engagement letter>
Limitations: <checklist for lawyer review only; never certifies regulatory compliance or enforceability of a costs agreement>
```

## Fail closed

Return `NOT READY` when no engagement letter, costs agreement, costs
disclosure or engagement facts are supplied, or when the practising
jurisdiction cannot be identified. Never certify that a costs disclosure or
costs agreement complies with LPUL or any Legal Profession Act, and never rely
on unverified dollar thresholds from memory. Never infer client consent, s 170
commercial-client status or principal approval from silence. Route
non-Australian jurisdictions `OUTSIDE SCOPE`.
