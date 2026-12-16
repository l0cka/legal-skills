# Practice context schema

A single controlled file (`practice-context-v<n>.md`) that captures shared
Australian practice or organisation facts once and supplies optional per-area
sections for the nine areas that use a profile. Every area's own schema and
`configure-*` skill remains authoritative for area-specific rules; this file
avoids repeating identity, jurisdictions, responsible lawyer and approval
fields across up to nine separate documents.

## Precedence and compatibility

- **Single file or per-area files**: A practice may attach one unified
  `practice-context-v<n>.md`, individual per-area profiles (such as
  `employment-profile-v3.md` or `review-playbook-v2.md`), or both.
- **Explicit override**: When both a unified practice context and a standalone
  area profile are supplied in the same session, the standalone area profile
  governs for that area and any conflict is surfaced for human review.
- **Fail-closed controls unchanged**: Every area's missing-profile behaviour
  and fail-closed boundary in [profile-guide.md](profile-guide.md) still
  applies. A unified file whose `profile.status` is `draft` or `retired`, or
  whose `approved_by` / `approved_date` fields are blank, is **not** an
  approved profile.

## Required shared block

```yaml
profile:
  identifier: <short-slug, e.g. firm-practice-context>
  version: <integer, immutable per change>
  status: draft # draft | approved | retired; only an authorised human may set approved
  as_at: <YYYY-MM-DD>
  approved_by: # role of authorised human approver; leave blank until approved
  approved_date: # YYYY-MM-DD; leave blank until approved
  review_due: <YYYY-MM-DD or unknown>

practice:
  role: <law-firm | in-house | sole-practitioner | clc | government>
  entity_name: <legal name of practice or organisation, or unknown>
  entity_type: <partnership | incorporated-legal-practice | proprietary-company | public-company | sole-trader | association | unknown>
  abn_acn: <ABN/ACN if verified against ABR/ASIC, else unknown>
  listed_or_regulated: <none | ASX-listed | APRA-regulated | AFSL | ACL | unknown>
  jurisdictions: [<Cth, NSW, VIC, QLD, WA, SA, TAS, ACT, NT>]
  default_governing_law: <Australian state or territory, or unknown>
  primary_forums: [<e.g. Federal Court of Australia, Supreme Court of NSW, Supreme Court of Victoria>]
  registry_holiday_table: <nsw | vic | qld | wa | sa | tas | act | nt | unknown>
  responsible_lawyer: <role, e.g. Managing Partner / General Counsel / Principal Solicitor>
  confirmer: <role responsible for confirming candidate dates before diary entry>
  diary_system: <name of the practice's diary / practice management system of record>
  house_style: <Australian spelling, AGLC4 citations, clause numbering preference>
```

## Optional per-area extension blocks

Include only the sections for practice areas the team uses. Each section maps
to its owning schema:

| Key | Practice area | Owning schema |
| --- | --- | --- |
| `deadlines` | Litigation deadlines | [deadline-profile-schema.md](deadline-profile-schema.md) |
| `employment` | Employment and Fair Work | [employment-profile-schema.md](employment-profile-schema.md) |
| `drafting` | Commercial drafting | [drafting-profile-schema.md](drafting-profile-schema.md) |
| `contract_review` | Contract review | [review-playbook-schema.md](review-playbook-schema.md) |
| `consumer_competition` | Consumer and competition | [consumer-competition-profile-schema.md](consumer-competition-profile-schema.md) |
| `corporations_governance` | Corporations governance | [governance-profile-schema.md](governance-profile-schema.md) |
| `ai_governance` | AI governance | [ai-governance-profile-schema.md](ai-governance-profile-schema.md) |
| `aml_ctf` | AML/CTF | [aml-ctf-practice-profile-schema.md](aml-ctf-practice-profile-schema.md) |
| `triage` | Legal triage | [centre-profile-schema.md](../skills/configure-legal-triage/references/centre-profile-schema.md) |

## Control rules

1. `unknown` is a valid answer for any field and is never read as `no`.
2. Never store client names, matter facts, personal information, credentials or
   privileged advice in a practice context file.
3. No assistant or skill may set `status: approved` or populate `approved_by` /
   `approved_date` without an explicit statement of role and date from an
   authorised person in the session.
4. Every material change increments `profile.version` and creates a new file
   (never silently overwriting an approved version).
