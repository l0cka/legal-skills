# Currency audit — 4 December 2026

Scope: targeted live verification of the December 2026 Next Steps from
[2026-11-16-currency-audit.md](2026-11-16-currency-audit.md), Commonwealth Acts
registered on the Federal Register of Legislation API
(`api.prod.legislation.gov.au`), `Acts Interpretation Act 1931 (Tas) s 29`,
and reachable Court AI protocol pages, as at 4 December 2026
(Australia/Sydney).

## Method and limits

- Live Federal Register of Legislation API checks ran via
  `python3 scripts/check_currency.py --today 2026-12-04 --live-frl` and
  `frl_lookup.py` against `api.prod.legislation.gov.au`.
- Targeted read-only HTTP requests were made to official government and court
  sites without bypassing any bot challenge or HTTP 403 block.
- `lawCheckedOn` in `plugins/legal-skills/catalog.json` is unchanged because
  not every source in each area was re-verified in this pass.

## Verified results

| Area | Item | Finding | Status |
| --- | --- | --- | --- |
| aml-ctf | `amlctf-amendment-bill-2026` | **Enacted.** Registered as *Anti-Money Laundering and Counter-Terrorism Financing Amendment Act 2026* (Act No. 106 of 2026, Title/Register ID `C2026A00106`), Royal Assent 26 November 2026, registered on FRL 30 November 2026 (`InForce`). As-made commencement table not yet read in full | Verified via `api.prod.legislation.gov.au` (`C2026A00106`) |
| ai-governance, privacy-cybersecurity | `online-safety-digital-duty-of-care-2026` | **New enacted Act.** *Online Safety Amendment (Digital Duty of Care) Act 2026* (Act No. 117 of 2026, `C2026A00117`), Royal Assent 2 December 2026, registered 3 December 2026 (`InForce`). Added to AI watch register for primary-source review | Verified via `api.prod.legislation.gov.au` (`C2026A00117`) |
| litigation-deadlines | *Administrative and Judicial Review Legislation Amendment Act 2026* | **New enacted Act.** Act No. 110 of 2026 (`C2026A00110`), Royal Assent 26 November 2026, registered 30 November 2026 (`InForce`). Flagged to inspect for any ART / ADJR deadline or review-pathway changes | Verified via `api.prod.legislation.gov.au` (`C2026A00110`) |
| litigation-deadlines | `tas-courts.json` `tas-aia-s29` | **Resolved from pending.** *Acts Interpretation Act 1931* (Tas) s 29 read in full on `legislation.tas.gov.au`: s 29(3) defines excluded days as Sunday, statutory holidays and public holidays (not Saturday); s 29(4) rolls filing/registration deadlines over whenever the office is not open; s 29(6) excludes excluded days for periods not exceeding 6 days | Verified at `legislation.tas.gov.au/view/whole/html/inforce/current/act-1931-059` |
| consumer-competition | `C2004A00109` (CCA) | Live compilation remains `C2026C00486` (compilation 168); `official-source-register.md` still records `C2026C00405` in its snapshot row (flagged by `check_currency.py --live-frl`) | Verified via `api.prod.legislation.gov.au` |
| privacy-cybersecurity | Children's Online Privacy Code | FRL search returned 0 titles; Code still not registered as at 4 December 2026 (ahead of 10 December 2026 deadline). Privacy Act latest compilation remains `C2026C00227` | Verified via `api.prod.legislation.gov.au` |
| corporations-governance | *Treasury Laws Amendment (Financial Reporting System Reform) Act 2026* | Confirmed `C2026A00061` (`InForce`, Act No. 61 of 2026) on FRL | Verified via `api.prod.legislation.gov.au` |
| legal-research | `fcfcoa-pd-ai` | Pages 1–2 of `fcfcoa_pd_-_use_of_artificial_intelligence_-_pd-ai_-_0526v1.pdf` read at `fcfcoa.gov.au` (applies to Division 1 and Division 2 proceedings and all court users including embedded AI tools); subsequent fetch for later pages timed out | Partially read at `fcfcoa.gov.au` |

## Blocked or not verified in this pass

- `fwc.gov.au` (HTTP 403 on direct fetch): final generative AI guidance note PDF still unread.
- `courts.qld.gov.au` (HTTP 403): District Court PD 12 of 2025 and Supreme Court PD 2 of 2026 still unread.
- `oaic.gov.au` (HTTP 403/404): ADM guidance PDFs and Children's Online Privacy Code page not fetched.
- `fcfcoa.gov.au` (read timeout on pages 3+): remainder of `PD-AI` (evidence/disclosure/verification clauses) still unread.
- `courts.sa.gov.au` / `vcat.vic.gov.au` / `supremecourt.tas.gov.au` / `countycourt.vic.gov.au`: guideline PDFs not located via direct HTTP fetch.
- As-made texts of `C2026A00106`, `C2026A00110`, and `C2026A00117` (commencement tables and operative amendments) require reading the full Acts on `legislation.gov.au`.
