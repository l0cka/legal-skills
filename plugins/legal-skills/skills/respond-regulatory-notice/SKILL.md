---
name: respond-regulatory-notice
description: Triage an Australian compulsory regulatory notice or subpoena (ASIC, ACCC s 155, ATO s 353-10, OAIC, FWO) - power, deadline, secrecy and LPP hold. For privilege logs use `$build-privilege-log`. Never responds to a regulator.
---

# Respond to Regulatory Notice

## Scope

Prepare a structured first-response triage and compliance plan for an
Australian compulsory regulatory notice or court subpoena — including ASIC
notices (`ASIC Act 2001 (Cth) ss 19, 30, 33`), ACCC notices
(`Competition and Consumer Act 2010 (Cth) s 155`), ATO notices
(`Taxation Administration Act 1953 (Cth) s 353-10`), OAIC notices
(`Privacy Act 1988 (Cth) s 44`), Fair Work Ombudsman notices
(`Fair Work Act 2009 (Cth) s 712`), AUSTRAC notices (`AML/CTF Act 2006 (Cth)
ss 49, 202`) and civil subpoenas — for urgent qualified lawyer review. Do not
use to respond to a regulator, assert or waive legal professional privilege,
challenge validity, or give final legal advice.

Read [../../references/governance-source-and-control-method.md](../../references/governance-source-and-control-method.md)
and [../../references/governance-profile-schema.md](../../references/governance-profile-schema.md)
before responding. Verify every statutory power, secrecy duty and penalty
provision as in force at the notice date through
`$check-commonwealth-legislation` (or the matching state checker for state
regulators or subpoenas).

For privilege logs use `$build-privilege-log`.

## Workflow

1. Freeze the notice and check immediate risks.
   - Record the issuing regulator or court, recipient entity/individual,
     purported statutory power, date of issue, date and method of service,
     stated compliance date/time, and exact scope of documents or examination
     demanded.
   - Flag **immediate preservation and secrecy risks first**:
     - Litigation / document-destruction hold (stopping auto-deletion and
       notifying IT under tight need-to-know controls).
     - Statutory confidentiality / non-disclosure / tipping-off restrictions
       (for example `ASIC Act s 127` / examination confidentiality directions,
       `AML/CTF Act` tipping-off rules, or non-disclosure terms on the face of
       the notice). Never draft broad internal circulars before a lawyer
       confirms who may be told.
2. Verify the statutory basis as at the notice date.
   - Route verification of the cited statutory power, compliance-period rules,
     privilege/self-incrimination carve-outs and offence/penalty provisions to
     `$check-commonwealth-legislation` (and `$map-reporting-obligations` if an
     AUSTRAC s 49/202 notice engages LPP-form rules).
   - Check face-of-notice formalities as a lawyer review checklist (named
     recipient, stated matter/statutory threshold, authorised delegate
     signature, reasonable time to comply, conduct-money rules for subpoenas).
     Flag potential defects for counsel; never advise non-compliance.
3. Map deadlines and extension posture.
   - Record the stated compliance deadline and any staged-production or
     extension-request window. Route any rule-fixed court or subpoena deadline
     to `$compute-procedural-deadlines` (never compute dates by model
     arithmetic).
4. Set up the production and privilege workstream.
   - Route document collection indexing to `$build-document-index` and
     privilege/claim preservation to `$build-privilege-log` (preserving
     dominant-purpose LPP claims and flagging whether the empowering statute
     abrogates self-incrimination privilege with use/derivative-use immunity).
   - Flag board, D&O insurer, continuous disclosure (`Corporations Act
     s 674` / ASX LR 3.1) and co-regulator escalation questions for
     `$assess-director-duties-governance` where relevant.
5. Report using the result contract.

## Result contract

Lead with `READY FOR HUMAN REVIEW`, `READY WITH QUALIFICATIONS`, `NOT READY` or
`OUTSIDE SCOPE`.

```text
DRAFT - LAWYER REVIEW REQUIRED
Notice summary: <issuer; recipient; cited statutory power; service date; stated compliance deadline>
Immediate holds and secrecy: <document preservation hold; statutory confidentiality/tipping-off limits; need-to-know list>
Statutory verification: <provisions verified via $check-commonwealth-legislation or state checker; evidence state>
Validity and scope review points: <face-of-notice formalities and scope questions for counsel; never advice to refuse>
Privilege and self-incrimination flags: <LPP preservation steps; self-incrimination/use-immunity check; hand-off to $build-privilege-log>
Production and governance hand-offs: <$build-document-index; $build-privilege-log; $assess-director-duties-governance; insurer/ASX flags>
Human decision gate: <responsible lawyer / partner to confirm secrecy perimeter, extension request, LPP claims and regulator communications>
Limitations: <triage plan only; not legal advice; never authorise non-compliance or contact a regulator without human approval>
```

## Fail closed

Return `NOT READY` when the notice text, issuing body or cited statutory power
is not supplied. Never advise a recipient to ignore or refuse a compulsory
notice, never decide whether a notice is invalid, never determine that a
document is privileged or that privilege is waived, never calculate dates by
model arithmetic, and never send communications to a regulator, court or third
party without explicit human authorisation. Route non-Australian regulators
`OUTSIDE SCOPE`.
