# Triage result contract

Lead with one permitted status and the label `DRAFT - HUMAN CONFIRMATION
REQUIRED`.

```text
Status: <permitted status>
Record label: DRAFT - HUMAN CONFIRMATION REQUIRED
Enquiry reference: <centre-safe reference; no client name>
Profile: <profile ID, version, status and review due date>
Prepared: <date, time and Australian timezone>

Urgency and safety:
- Observed trigger: <fact or none identified>
- Configured pathway: <pathway and policy ID, or gap>
- Immediate staff action: <action or none>

Conflict-check boundary:
- Status: <passed / pending / uncertain / not started>
- Checked outside model: <yes / not confirmed>
- Further substantive intake permitted: <yes / no / human decision>

Enquiry summary:
- Client-stated problem: <de-identified summary>
- Help sought: <client's requested help>
- Jurisdiction or forum: <supplied facts; do not give a legal conclusion>
- Key dates or next event: <dates and source>
- Access and communication needs: <voluntarily supplied needs>

Configured pathway assessment:
- Supplied fact: <fact>
- Configured rule: <rule ID and source policy ID>
- Provisional assessment: <possible fit / possible mismatch / unresolved>
- Missing information or assumptions: <items>

Proposed next step:
- Internal pathway: <service and staff step, if any>
- Referral: <current profile entry, scope and verification date, if any>
- Consent required: <yes / not applicable>
- No acceptance or availability promise: confirmed

Human decision required:
- Decision owner: <configured role>
- Questions for reviewer: <bounded questions>
- Model output adopted without review: no

Limitations:
- This is a provisional triage aid, not legal advice, a conflict check, a
  merits assessment, a service decision or a client record.
```

## Evidence rules

- Cite profile rule IDs and source policy IDs, not generic legal knowledge.
- Separate the person's account, staff-supplied information, system status,
  model inference and unresolved uncertainty.
- Do not include names, contact details, addresses, dates of birth, document
  numbers or unnecessary third-party information.
- Do not state that no legal right, remedy or service exists merely because the
  configured profile has no matching pathway.
- Do not convert the draft into a client record or send a referral.

## Worked example

An abbreviated completed record. Every value is illustrative; real records cite
the centre's own profile rule IDs.

```text
PROVISIONAL PATHWAY IDENTIFIED
Record label: DRAFT - HUMAN CONFIRMATION REQUIRED
Enquiry reference: ENQ-2026-0341
Profile: clc-example-profile v1.2, approved, review due 2026-11-01
Prepared: 2026-08-14 10:15 Australia/Sydney

Urgency and safety:
- Observed trigger: None identified from supplied facts
- Configured pathway: Not engaged
- Immediate staff action: None

Conflict-check boundary:
- Status: pending
- Checked outside model: yes
- Further substantive intake permitted: human decision

Enquiry summary:
- Client-stated problem: Tenant received a termination notice for the rented
  premises and disputes the stated ground
- Help sought: Advice about responding before the vacate date
- Jurisdiction or forum: NSW stated by staff; no legal conclusion drawn
- Key dates or next event: Vacate date 2026-09-05 (from the notice)
- Access and communication needs: Interpreter requested (Vietnamese)

Configured pathway assessment:
- Supplied fact: Residential tenancy termination dispute, NSW
- Configured rule: RULE-TEN-02 (policy POL-SCOPE-01)
- Provisional assessment: possible fit
- Missing information or assumptions: Notice type not yet sighted by staff

Proposed next step:
- Internal pathway: Tenancy advice list, subject to conflict check outcome
- Referral: None proposed at this stage
- Consent required: not applicable
- No acceptance or availability promise: confirmed

Human decision required:
- Decision owner: Intake supervisor
- Questions for reviewer: Confirm notice type and conflict-check outcome
  before booking
- Model output adopted without review: no

Limitations:
- This is a provisional triage aid, not legal advice, a conflict check, a
  merits assessment, a service decision or a client record.
```
