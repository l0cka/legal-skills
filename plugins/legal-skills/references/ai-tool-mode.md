# AI-tool mode

Rules for AI-tool bundles built for hosts outside the plugin runtime. Two
bundle profiles exist:

- **No-code profile** (`legal-skills-ai-<version>.zip`, default): for hosts
  that cannot run code. All helper code is omitted and replaced by `no-code.md`
  procedures and the deadline calculator workbook.
- **Offline code profile** <!-- ai-tool:code -->(`--profile offline-python`,
  `legal-skills-offline-python-<version>.zip`)<!-- /ai-tool:code --><!-- ai-tool:bundle: (offline runtime zip) -->:
  for hosts that run offline code in a sandbox with no internet access and no
  package installation<!-- ai-tool:code --> (no script networking or `pip`)<!-- /ai-tool:code -->.
  Offline helpers ship and run locally; the two network-only Federal Register
  skills still use `no-code.md`.

Hosts that run the full plugin with live command execution ignore this file.

## What changes

- Eleven skills ship code in the plugin: `check-commonwealth-legislation`,
  `check-nsw-legislation`, `check-victoria-legislation`,
  `check-queensland-legislation`, `trace-commonwealth-legislative-change`,
  `check-australian-privacy-principles`, `route-case-citation`,
  `configure-legal-triage`, `compute-procedural-deadlines`,
  `build-evidence-chronology` and `build-negotiation-redline-memo`.
  Seven more skills depend on those helpers: `map-tribunal-review-deadlines`
  uses the deadline computation; `build-document-index`, `build-privilege-log`
  and `map-evidence-inconsistencies` use the Word, Excel, PDF and visual
  preview helpers; `review-commercial-agreement` and
  `review-draft-against-checklist` use the optional Excel schedule helper; and
  `verify-deadline-basis` needs a code-computed table digest that is not
  computed in no-code mode. Each of these eighteen code-dependent skills has an
  `AI-tool mode` section and a matching `no-code.md` procedure.
- **Network-only versus offline split (2 vs 16):** Only two code-dependent
  skills make live HTTP calls to the Federal Register of Legislation:
  `check-commonwealth-legislation` and `trace-commonwealth-legislative-change`.
  In the offline code profile, those two remain stripped to `no-code.md`, while
  the other sixteen offline code-dependent skills retain their local helpers
  (including offline `.docx`, `.xlsx`, PDF extraction, visual preview,
  word-level redlining, citation parsing, URL construction, APP comparison,
  triage validation and deadline computation). Optional libraries or external
  renderers fail closed with `UNAVAILABLE` if absent from the host image.
- **Offline runtime verification rule:** Offline helpers never access the
  internet and cannot install packages<!-- ai-tool:code --> (no `pip install`)<!-- /ai-tool:code -->.
  Live legislation and judgment verification still requires the host's built-in
  browsing on official publishers only, or lawyer-uploaded official copies;
  otherwise fail closed (`NOT VERIFIED` or `UNVERIFIABLE`).
- The model never computes a date. In no-code mode a deadline result names the
  rule, its source, the inputs a person needs and `not computed`, unless a
  person fills the deadline calculator workbook
  (`references/deadline-calculator.xlsx`) and supplies its result. That result
  is a candidate, never the binding deadline, and the workbook keeps every gate
  and refusal of the deterministic computation (it also ships in the offline
  code profile as a human-review fallback).
- Each skill that lacks live execution in the active profile has a `no-code.md`
  procedure beside its `SKILL.md`: a spreadsheet where a calculation is needed,
  a checklist or record where judgement or a manual lookup is enough. Where
  neither can do the job honestly, the procedure says so: digests stay not
  computed, and live legislation status stays `NOT VERIFIED` until a source is
  opened.
- Legislation checks give the official source and the search steps. If the
  host cannot browse, the result is `NOT VERIFIED` until a person supplies the
  source text.
- Validation and comparison steps are manual in no-code mode and are reported
  as manual. A manual check never supports an approved status. A skill's own
  `AI-tool mode` section says which other statuses a manual check can support.

## Reading the skills

- A dollar-prefixed skill name inside a skill's text means: open
  `skills/<name>/SKILL.md`. If that skill is not in this zip, say so and flag
  it; do not guess its content.
- Skills described as typed commands (`setup`, `start`, `check-citations`,
  `preflight-filing`, `help`) are asked for by name here. When the user types
  one, ignore any `/legal-skills:` or `$` prefix on the command.
- In no-code mode, a passing `--require-approved` validation for a legal triage
  profile cannot run in the bundle (in the offline code profile, the bundled
  offline validator runs locally). In no-code mode, treat the profile as
  validated only when a person at the centre confirms it passed outside this
  host, and compare its review dates with today's date (ask the person for it
  if the host cannot supply it): any date that has passed means do not use it
  for live triage.
- In no-code mode, warnings in the rule tables that describe how the
  computation counts or rounds describe what the workbook does (in the offline
  code profile, they also describe the bundled offline deadline calculator).
  Without the workbook or the offline calculator nothing is computed: read them
  as the rule's caveats.

## What does not change

- Official-source verification at use, fail-closed statuses, the result
  contracts and the human review gates apply as written in each skill.
- The model never does date arithmetic, with or without code.
- In no-code mode (and for any skill stripped to `no-code.md` in the offline
  code profile), any other mention of a computation step in a skill means the
  same identify-only output.

## Firm context

Firm material goes in `reference/firm/` after upload or in the host's own
store, never in the repository. See `reference/firm/README.md`.
