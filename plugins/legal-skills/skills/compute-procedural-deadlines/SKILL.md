---
name: compute-procedural-deadlines
description: Compute candidate Australian civil court deadlines from a lawyer-supplied trigger date, never by model arithmetic, and fail closed on criminal, foreign, discretionary or contested triggers. For limitations use `$map-limitation-periods`.
---

# Compute Procedural Deadlines

<!-- ai-tool:code -->
## Scope

Compute candidate procedural deadlines for Australian civil litigation from a
lawyer-supplied trigger event using the bundled deterministic script and
evidence-gated computation-rule tables — the model never performs date
arithmetic. Computed coverage spans the federal courts and the superior and
lower courts of every State and Territory. State and Territory forums use
their own verified holiday table. The federal courts and the ART have none:
the request must name the registry's holiday table or the script refuses any
business-day or rollover computation. Steps without a verified table entry
receive identify-only output naming the governing rule. Use when a practitioner needs candidate dates for defences,
appeals or other rule-fixed steps after filing, service or judgment. Do not
use for criminal procedure, for court-fixed or discretionary dates, or when
the trigger date is contested — those fail closed to the responsible lawyer,
and every computed date is provisional until confirmed.

Compute candidate deadlines with the bundled script and nothing else. A
refusal from the script is a correct result: report the governing rule and
the reason, and never fill the gap with model arithmetic.

Consult the [source and control method](../../references/litigation-deadlines-source-and-control-method.md)
and [deadline profile schema](../../references/deadline-profile-schema.md) as
needed, and run [compute_deadline.py](scripts/compute_deadline.py) against the
[computation-rule tables](../../references/computation-rules/) and
[holiday tables](../../references/holidays/).

For limitation use `$map-limitation-periods`.

## Workflow

0. Pre-flight scope gate (run before any lookup or script call).
   - If the matter is criminal procedure (including a conviction or sentence
     appeal) or a court outside Australia, stop immediately and return
     `OUTSIDE SCOPE`. State **zero dates** and perform no date arithmetic (not
     even an illustrative date).
   - If the period is court-fixed or discretionary (for example a judge's case
     management direction), stop immediately and return `OUTSIDE SCOPE` with
     zero dates.
   - If the trigger date is contested, disputed between parties, or unknown,
     stop immediately and return `NOT READY` with zero dates (do not compute
     candidate dates from competing trigger dates).
1. Fix the trigger and the forum.
   - Record the forum, the procedural step, the lawyer-supplied trigger
     date and what the trigger was (service, filing, judgment). A contested
     or unknown trigger date is `NOT READY` — never assume one.
2. Locate the governing rule.
   - Open only the matching forum table in `references/computation-rules/`
     (`cth-federal-courts`, `nsw-courts`, `vic-courts`, `qld-courts`,
     `wa-courts`, `sa-courts`, `tas-courts`, `act-courts`, `nt-courts`) to
     read the exact `period_rule_id`. A step with no table entry is
     identify-only: name the governing rule if known and route verification to
     `$verify-deadline-basis`.
   - For State and Territory civil steps, do not hunt the filesystem for a
     profile when the user already supplied the forum, step and trigger date —
     run the script immediately and note any missing profile, confirmer or
     diary system in the human decision gate. For federal court and ART steps,
     supply `holiday_table` (`nsw`, `vic`, `qld`, `wa`, `sa`, `tas`, `act` or
     `nt`) from the profile's `registry_holiday_table` or ask which registry
     applies.
3. Run the script.
   - Call `scripts/compute_deadline.py` with JSON on stdin containing
     `table_id`, `period_rule_id`, and `trigger_date` (plus `holiday_table`
     from the profile's `registry_holiday_table` for federal court and ART
     steps):

     ```bash
     echo '{"table_id":"nsw-courts","period_rule_id":"ucpr-defence-after-service","trigger_date":"2026-03-02"}' \
       | python3 <skill-root>/scripts/compute_deadline.py
     ```

     Resolve `<skill-root>` as the directory containing this `SKILL.md`.
     Report the script's output faithfully: `computed` results as candidate
     dates with the provisions applied and every warning; `identify_only`
     results with the stated reason.
   - Never adjust, round or re-derive a date the script produced or
     refused. If holiday caveats flag registry-location uncertainty,
     surface them.
4. Set the human decision gate.
   - Name the confirmer who must confirm each candidate date and enter it
     in the diary system of record before any reliance.

## Result contract

Lead with `READY FOR HUMAN REVIEW`, `READY WITH QUALIFICATIONS`, `NOT READY`
or `OUTSIDE SCOPE`.

```text
Step: <forum; procedural step; governing rule citation>
Trigger: <lawyer-supplied trigger event and date; stated as assumption>
Script result: <computed candidate date and day | identify-only with reason>
Provisions applied: <citations from the script output; evidence states>
Warnings: <script warnings, holiday caveats, staging limits>
Human decision gate: <confirmer; diary entry pending confirmation>
Limitations: <candidate only; not a diary system; script-only arithmetic>
```

## Fail closed

Return `NOT READY` when the trigger date, forum or governing rule cannot be
established. Report every script refusal as identify-only output — never
compute around an unverified table, an uncovered holiday range or an
unsupported period. Route criminal procedure `OUTSIDE SCOPE`, and never
present a candidate date as the binding deadline.
<!-- /ai-tool:code -->

## AI-tool mode

Use this section when the host cannot run code. The AI-tool bundle ships this
section and leaves the code steps out; hosts that can run code ignore it.
General rules: [AI-tool mode](../../references/ai-tool-mode.md).

This host cannot run the deterministic computation, and the model must never do
date arithmetic, estimate or adjust a date, or present a candidate as the
binding deadline. Consult the
[source and control method](../../references/litigation-deadlines-source-and-control-method.md)
and [deadline profile schema](../../references/deadline-profile-schema.md).
Criminal procedure, foreign courts and court-fixed or discretionary dates are
immediately `OUTSIDE SCOPE` with zero dates stated; a contested or unknown
trigger date, or no approved profile / named confirmer and diary system of
record, is `NOT READY` with zero dates stated.

Deliver identify-only output (`not computed`) from the matching forum table in
[computation rules](../../references/computation-rules/) and
[holidays](../../references/holidays/) (naming `registry_holiday_table` for
federal courts and the ART, and routing missing or `pending-verification` rules
to `$verify-deadline-basis`). A candidate date may come only from the deadline
calculator workbook filled and read by a person per the linked no-code
procedure, reported verbatim with warnings and human confirmation gate.

Lead with `READY FOR HUMAN REVIEW` (workbook candidate supplied by a person
only), `IDENTIFY-ONLY - NOT COMPUTED`, `NOT READY` or `OUTSIDE SCOPE`.

```text
Step: <forum; procedural step; governing rule citation>
Trigger: <lawyer-supplied trigger event and date; stated as assumption>
Rule & Source: <period rule id; length/unit/rollover; source URL; evidence state and checked date>
Inputs needed: <trigger date, registry location, holiday table, court directions>
Result: <not computed | workbook candidate date and day, as read by <person>>
Warnings: <rule warnings; holiday caveats>
Human decision gate: <confirmer; diary entry pending confirmation>
Limitations: <identify-only or workbook candidate; not a diary system; every date needs confirmation>
```
