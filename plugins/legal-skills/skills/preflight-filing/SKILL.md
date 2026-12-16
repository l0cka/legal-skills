---
name: preflight-filing
description: Pre-flight check for a draft heading to an Australian court or tribunal: runs court AI protocol, citation verification and AGLC4 audit in one report. Run by typing it; never clears a filing.
disable-model-invocation: true
argument-hint: "[forum + paste or attach the draft]"
---

# Pre-Flight Filing

## Scope

A single typed command for checking a draft affidavit, witness statement,
expert report, chronology or written submissions before filing in an Australian
court or tribunal. It sequences three existing skills —
`$check-court-ai-protocol`, `$check-citations` and `$format-aglc4-citations` —
and collects their results into one **Court Filing Pre-Flight Report** with
explicit practitioner sign-off gates. It runs only when the user types it.

This skill adds sequencing, not legal clearance. Each underlying skill's scope,
official-source verification rule, result contract and fail-closed boundary
governs. Never certify that a filing complies with court rules or is ready to
lodge without qualified practitioner review.

## Workflow

1. Confirm inputs.
   - Record the target Australian court or tribunal, document type (affidavit,
     witness statement, expert report, submissions, chronology or index),
     whether generative AI assisted in preparing any part of the draft, and the
     date the law is checked as at (defaulting to today and stating it).
   - If no draft is supplied, return `NOT READY` and ask for the draft and
     target forum.
2. Run `$check-court-ai-protocol` for the target forum and document type.
   - Surface every prohibition (for example affidavit/witness-statement
     content bans), mandatory disclosure or non-use statement, hyperlink rule
     (such as the Fair Work Commission's hyperlink requirement), and
     confidentiality/controlled-environment restriction.
   - Never rely on the register snapshot alone; preserve any `UNVERIFIABLE` or
     unread-instrument qualification verbatim.
3. Run `$check-citations` across the entire draft.
   - Check every case citation, legislation reference and quoted passage in
     document order without sampling. Preserve every `NOT FOUND`,
     `NOT VERIFIED`, `UNVERIFIABLE` and `VERIFIED WITH QUALIFICATIONS` flag
     verbatim.
4. Run `$format-aglc4-citations` as a formatting consistency audit (keeping
   formatting strictly separate from source verification).
5. Consolidate into the result contract below.

## Result contract

Lead with `READY FOR HUMAN REVIEW`, `READY WITH QUALIFICATIONS`, `NOT READY` or
`OUTSIDE SCOPE`.

```text
Filing pre-flight: <document type; target forum; AI-assisted yes/no; as-at date>
1. Court AI protocol ($check-court-ai-protocol): <status; instrument; bans; required disclosure/statement; verification limits>
2. Citation verification ($check-citations): <total found; verified; qualified; NOT FOUND; NOT VERIFIED; UNVERIFIABLE; table>
3. AGLC4 formatting audit ($format-aglc4-citations): <issues flagged or none>
Filing blockers for practitioner sign-off: <itemised list of every NOT FOUND, prohibition, missing disclosure or unverified instrument>
Human decision gate: <responsible practitioner must personally verify every authority, confirm court-protocol compliance and authorise filing>
Limitations: <pre-flight report only; never clears a document for filing or replaces practitioner responsibility>
```

## Fail closed

Never state that a document complies with a court AI protocol, never clear a
filing or lodge a document, never upgrade `UNVERIFIABLE` or `NOT VERIFIED` to
`VERIFIED`, and never sample citations. Return `NOT READY` when the draft or
target forum is missing, and `OUTSIDE SCOPE` for non-Australian courts or
requests for legal advice.
