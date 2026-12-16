---
name: route-case-citation
description: Use first to verify any Australian case citation or authority, incl. possibly fabricated ones. Identifies the court and routes to its verifier. For quotes use `$verify-case-quote`. Not for treatment.
---

# Route Case Citation

## Scope

Parse an Australian case citation — medium-neutral, reported or bare case name
— identify the issuing court and jurisdiction, and route the request to the
matching official-source verification skill. Use first whenever a user asks to
verify, check or confirm an Australian case citation, judgment or authority,
including checking documents for fabricated or hallucinated citations. Do not
use for non-Australian citations, treatment analysis (overruled, followed,
distinguished), or substantive legal advice.

Consult [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
for citation grammar edge cases, official-source hierarchy and outcome
semantics.

Routing is deterministic because a medium-neutral citation names its issuing
court. This skill only identifies where verification must happen; it never
declares a citation verified.

For quotes use `$verify-case-quote`.

## Workflow

1. Extract every citation from the request or supplied document. Accept
   medium-neutral citations (`[2023] HCA 12`), reported citations
   (`(2020) 94 ALJR 1`) and bare case names (`Smith v Jones`).
   <!-- ai-tool:code -->
   - When command execution is available, pass all citations from the request
     or draft to the bundled parser in a single invocation rather than calling
     it once per citation:

     ```bash
     python3 <skill-root>/scripts/parse_citation.py "[2023] HCA 12" "(1992) 175 CLR 1" "[2024] NSWCA 137"
     ```

     Resolve `<skill-root>` as the directory containing this `SKILL.md`. The
     parser is offline and read-only: it reports citation type, court and the
     verification route for every argument in one JSON array, and proves
     nothing about whether any decision exists. Without command execution,
     apply the same grammar manually.
   <!-- /ai-tool:code -->
2. Route each citation.
   - `HCA`, and `CLR`/`ALJR` reported citations → `$verify-hca-judgment`.
   - NSW court and tribunal identifiers (`NSWSC`, `NSWCA`, `NSWCCA`,
     `NSWDC`, `NSWLEC`, `NSWCATAP`, …) and `NSWLR` → `$verify-nsw-judgment`.
   - `FCA`, `FCAFC`, `FedCFamC…`, `FCCA`, `FamCA`, `FamCAFC` and `FCR` →
     `$verify-federal-judgment`.
   - Queensland court and tribunal identifiers (`QSC`, `QCA`, `QDC`,
     `QMC`, `QCAT`, `QCATA`, `QPEC`, `QLC`, `QIRC`, …) and `Qd R` →
     `$verify-qld-judgment`.
   - Western Australian court and tribunal identifiers (`WASC`, `WASCA`,
     `WADC`, `WASAT`) and `WAR` → `$verify-wa-judgment`.
   - South Australian court and tribunal identifiers (`SASC`, `SASCA`,
     `SASCFC`, `SADC`, `SACAT`) and `SASR` → `$verify-sa-judgment`.
   - Commonwealth tribunal identifiers (`FWC`, `FWCFB`, `FWCA`, `ARTA`,
     `AATA`) → `$verify-tribunal-judgment`.
   - Recognised but unsupported courts and series (Victoria `VSC`/`VSCA`/
     `VCC`/`VCAT`/`VMC`/`VR`, Tasmania `TASSC`/`TASFC`/`TASR`, ACT
     `ACTSC`/`ACTCA`/`ACTMC`/`ACAT`/`ACTR`, NT `NTSC`/`NTCA`/`NTR`, and
     Takeovers Panel `ATP`) → report `UNVERIFIABLE` for that citation, include
     the `manual_source` court or tribunal URL returned by the parser as the
     manual check (and for Victoria note that full decisions sit on AustLII
     for human manual lookup), and say the jurisdiction is not yet supported.
   - A bare case name with no citation → route by any stated court or
     jurisdiction; if none, ask which court decided it or search the most
     plausible official publisher and say which was searched.
3. For an unrecognised report series, state that the series cannot be
   resolved from free official sources and route the underlying decision by
   court if the court is identifiable, otherwise report `UNVERIFIABLE`.
4. Hand each routed citation to its verification skill and consolidate the
   results in one table when more than one citation was checked.

## Result contract

For each citation report:

```text
Citation: <as supplied>
Citation type: <medium-neutral / reported / case name / unknown>
Issuing court: <court or not established>
Jurisdiction: <jurisdiction or not established>
Route: <verification skill, manual official source, or none>
Routing note: <resolution steps or unsupported-jurisdiction statement>
```

Routing itself never outputs `VERIFIED`. Only a verification skill that
inspected the official publisher may do that.

## Fail closed

When the citation is malformed, the court identifier is unknown, or the
request depends on a jurisdiction this plugin does not support, say so and
route to a manual official source. Never guess a court from a case name
alone, and never treat a routing result as evidence the decision exists.

## AI-tool mode

Use this section when the host cannot run
code. The AI-tool bundle ships this section and
leaves the code steps out; hosts that can run code ignore it. General rules:
[AI-tool mode](../../references/ai-tool-mode.md).

Apply the grammar in the
[case law verification method](../../references/case-law-verification-method.md)
by hand: read the
court identifier in the medium-neutral citation or the report series, then
use the routing table in step 2. State in the routing note that the citation
was parsed manually. A manual parse proves nothing about whether the decision
exists.
