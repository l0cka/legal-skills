---
name: verify-case-quote
description: Verify a quoted Australian judgment passage against the official publisher, with paragraph pinpoint. Use after citation verification. For citations use `$route-case-citation`. Not for paraphrase.
---

# Verify Case Quote

## Scope

Verify that a quoted passage attributed to an Australian judgment actually
appears in the decision as published by the official court publisher,
reporting the paragraph or page location and itemising any divergence. Use
after the citation itself is verified, when a user asks whether a quote is
genuine, accurately transcribed or correctly pinpointed, including checking
documents for fabricated quotations. Do not use on text from aggregators or
memory, for paraphrase assessment, or for interpretation or legal advice.

A quote check runs only against judgment text obtained from the official
publisher in the same session — via `verify-hca-judgment`,
`verify-nsw-judgment`, `verify-federal-judgment`, `verify-qld-judgment`,
`verify-wa-judgment`, `verify-sa-judgment`, `verify-tribunal-judgment`, or a
direct official-publisher fetch applying the same verification rules.
Text from an aggregator, a secondary source or model memory proves nothing.

Consult [../../references/case-law-verification-method.md](../../references/case-law-verification-method.md)
for edge cases, access rules and restriction handling.

For the citation use `$route-case-citation`.

## Workflow

1. Fix the scope and fetch once.
   - Require a verified citation and the official publisher's text of the
     decision. If the citation is not yet verified, verify it against the
     issuing court's official publisher in the same pass rather than chaining
     separate skill calls when a direct official URL is known (for 1998–current
     High Court citations `[YYYY] HCA N`, the official PDF sits at
     `https://www.hcourt.gov.au/sites/default/files/eresources/<YEAR>/HCA/<N>.pdf`);
     invoke the matching verifier skill only when court-specific search rules
     or coverage boundaries are needed. If the official text cannot be
     verified, the quote check is `UNVERIFIABLE` — do not proceed on unofficial
     text.
   - Save and extract the official judgment text once in the session's writable
     temporary directory, then run the restriction check, quote search,
     surrounding-paragraph readout and word-for-word comparison in one pass
     rather than across separate turns.
   - Return `OUTSIDE SCOPE` for paraphrase assessment ("is this a fair
     summary"), interpretation or advice.
2. Check restrictions before quoting.
   - If the decision page or extracted judgment text carries a restriction,
     suppression or non-publication notation covering the passage, report the
     notation and do not reproduce the restricted content.
3. Search and compare word for word.
   - Search the official text for the exact supplied passage first, then for a
     normalised form (straight quotes, collapsed whitespace, expanded ellipses
     and case-insensitive matching). Treat an ellipsis in the supplied quote as
     a permitted omission and check the surrounding fragments in order.
   - Never eyeball a partial fragment match. Compare the full supplied quote
     against the extracted published passage word by word (using a literal
     diff or exact-string check where available), checking every negation,
     polarity, quantifier, modal and numerical term (`not`, `no`, `never`,
     `only`, `may`, `must`, `shall`, `majority`/`minority`,
     `interstate`/`intrastate`, dates and timeframes).
4. Locate and classify divergences.
   - Record the paragraph number or page marker where the passage appears and
     check whether any supplied pinpoint matches.
   - Itemise every divergence between the supplied quote and the published text
     side by side (supplied vs published).
   - Never report `VERIFIED` if even a single word is added, omitted,
     substituted or inverted. Any substantive or meaning-altering word change
     (such as inserting or dropping `not`, or replacing `majority` with
     `minority`) is a misquotation: report `NOT FOUND` (citing the closest
     published passage and exact wording difference under `Divergences:`).
     Reserve `VERIFIED WITH QUALIFICATIONS` for minor non-substantive
     transcription differences (spelling, punctuation, emphasis) or pinpoint
     mismatches with every divergence itemised.
5. Report using the result contract.

## Result contract

Lead the response with the exact ALL-CAPS status token on its own line:
`VERIFIED` only for a verbatim match at the supplied pinpoint (allowing only
harmless whitespace or smart-quote normalisation),
`VERIFIED WITH QUALIFICATIONS` for a minor non-substantive transcription
difference or pinpoint mismatch with every divergence itemised, `UNVERIFIABLE`
when the official text is unavailable, `NOT FOUND` when there is no match in
the verified text or when a substantive word is added, omitted or inverted — a
fabrication or misquotation flag even where the case is genuine — or
`OUTSIDE SCOPE`.

```text
Requested check: <quote and attributed citation as supplied>
Jurisdiction: <from the verified citation>
Official case name: <as published>
Medium-neutral citation: <as verified>
Quote located at: <paragraph or page marker, or not found>
Supplied pinpoint: <as supplied and whether it matches, or none supplied>
Divergences: <none / itemised differences between supplied and published text>
Restrictions: <none observed / notation preserved verbatim>
Official sources: <exact URLs of the text actually searched>
Checked: <date and Australian timezone>
Limitations and review: <what remains unverified and the human-review point>
```

## Fail closed

Return `UNVERIFIABLE`, not `NOT FOUND`, when the official text could not be
obtained, is incomplete, or the passage may fall in a portion the publisher
did not reproduce. Return `NOT FOUND` only when the full official text was
searched in exact and normalised forms with no match. Never reconstruct a
"probable" quote, never verify against memory, and never present a located
quote as support for any legal proposition.
