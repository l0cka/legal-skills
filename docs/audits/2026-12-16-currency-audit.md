# Currency audit — 16 December 2026

Scope: live Commonwealth, State and Territory legal currency verification
following [2026-11-16-currency-audit.md](2026-11-16-currency-audit.md) and
[2026-12-04-currency-audit.md](2026-12-04-currency-audit.md), covering the
1 December and 10 December 2026 commencements, newly registered Acts and
instruments on the Federal Register of Legislation, Court AI protocol PDFs,
procedural deadline rules, holiday tables, and official court/legislation
publisher search endpoints, as at 16 December 2026 (Australia/Sydney).

## Method and limits

- Two read-only verification passes (`currency-federal` and `currency-states`)
  ran against official primary sources only, plus live publisher URL checks on
  official court judgment sites (`fcfcoa.gov.au`, `hcourt.gov.au`,
  `caselaw.nsw.gov.au`).
- Commonwealth legislation was checked via `scripts/check_currency.py --today
  2026-12-16 --live-frl`, the Federal Register of Legislation API
  (`api.prod.legislation.gov.au`), and verbatim official as-made / compilation
  EPUB HTML and Explanatory Statement PDFs on `legislation.gov.au`.
- Three user-downloaded official copies (`act-2011-010.pdf`,
  `qcat-practice-direction-10-of-2025-accuracy-of-references-in-submissions.pdf`,
  and `use-artificial-intelligence-court-users-practice-note.docx`) were
  supplied via an archive on 16 December 2026, extracted and verified locally,
  and deleted from `/tmp` (copies are not kept in the repository).
- No bot challenge, WAF block or HTTP 403/999 response was bypassed; blocked
  official URLs are recorded separately below.
- Watch registers preserve their `as_at` snapshot date and `status_at_snapshot`
  text; verified findings are written into `reviewed_on` (`2026-12-16`),
  `status_at_review` and `review_basis`.
- `lawCheckedOn` in `plugins/legal-skills/catalog.json` is unchanged for all 17
  practice areas because every area still has blocked or unverified primary
  sources. All 17 areas remain `ok` (71–147 days before the 183-day limit).

## Results

| Area | Item | Finding | Status |
| --- | --- | --- | --- |
| privacy-cybersecurity, commercial-drafting, ai-governance | Privacy Act 1988 (`C2004A03712`); APP 1.7–1.9 | **Now in force from 10 Dec 2026** (`C2024A00128` Sch 1 Pt 15 items 87–88; item 89 application). Latest registered compilation remains `C2026C00227` (Comp 104, 4 Jun–10 Dec 2026) with `hasCommencedUnincorporatedAmendments = true`. Prospective versions: `2027-01-01` (`C2026A00072` Sch 1 items 46–47: `s 33C(1)(h)` & `APP 7.8(aa)`) and `2027-12-02` (`C2026A00117` Sch 2 Pt 2 items 53–53A: eSafety as `enforcement body` in `s 6(1)(ac)` & `s 33C(1)(fa)`). `Privacy Regulations 2025` (`F2025L01377`) unchanged | Verified via `api.prod.legislation.gov.au` and as-made texts of `C2026A00072` and `C2026A00117` |
| privacy-cybersecurity, commercial-drafting | *Privacy (Children's Online Privacy) Code 2026* (`F2026L01709`) | **Registered 10 Dec 2026; commences 10 Dec 2027.** Made 8 Dec 2026 by the Australian Information Commissioner under s 26GC(1) and registered 10 Dec 2026. FRL displays `InForce` from registration, but s 2 table item 1 defers operational commencement to the day after the 12-month period beginning on registration (`2027-12-10`). Covers s 26GC(5)(a) entities plus specified child-oriented online services (excluding health services and non-government primary/secondary schools, ss 4, 7–9) | Verified verbatim in `F2026L01709` as-made text and Authorised Explanatory Statement on `legislation.gov.au` |
| privacy-cybersecurity | `privacy-tranche-2`; WA PRIS breach scheme | AGD consultation page confirms Exposure Draft *Privacy Amendment (Personal Data Protection) Bill 2026* still "remains subject to further consideration by government"; no Privacy Bill enacted in 2026 Acts through No. 123 (`C2026A00123`). WA PRIS Act 2024 (`00-g0-03`) and WA Government / OAIC WA pages confirm Part 2 Div 6 serious data breach reporting commences **1 January 2027** (`SL 2026/203`) | Verified on `consultations.ag.gov.au`, `api.prod.legislation.gov.au`, `legislation.wa.gov.au` and `wa.gov.au` |
| aml-ctf | `C2026A00106` (*AML/CTF Amendment Act 2026*); `C2006A00169` (`C2026C00520`) | **Sch 3 in force from 27 Nov 2026.** Verified s 2 table: ss 1–3 on 26 Nov 2026; Sch 3 Pts 1–7 on **27 Nov 2026** (incorporated in AML/CTF Act Comp 64 **`C2026C00520`**, reg 7 Dec 2026); Sch 2 (terrorism financing definition) on **24 Dec 2026**; Sch 1 (high-risk mechanisms) on **1 Jul 2027**. Under Sch 3 Pt 3 (items 14–23, applying to notices given on/after 27 Nov 2026), `ss 49(4)` and `202(5)` require LPP forms for notices to be given **to the notice issuer** (not AUSTRAC CEO), and `s 176(1A)` allows either issuer or AUSTRAC CEO to seek civil penalty orders | Verified verbatim in `C2026A00106` as-made text and `api.prod.legislation.gov.au` (`C2006A00169`) |
| aml-ctf | `lpp-ministerial-guidelines` (`F2026N00951`); Rules & AUSTRAC guidance | **Guidelines made and registered.** *AML/CTF Legal Professional Privilege Guidelines 2026* (`F2026N00951`, Notifiable Instrument under s 242A(1)), made 14 Dec 2026 by the Minister for Home Affairs and registered/in force **15 Dec 2026** (22 pp: reporting/compulsory notices, examinations, monitoring warrants on law firm vs non-law firm premises, privileged containers, dispute resolution). AML/CTF Rules 2025 (`F2026C00274`) and Transitional Rules 2026 (`F2026C00452`) unchanged. AUSTRAC published five guidance updates on **14 Dec 2026** implementing `C2026A00106`; starter kit remains v1.1 (10 Jun 2026); AUSTRAC LPP page (18 Nov 2026) and Home Affairs draft page lag behind `C2026A00106`/`F2026N00951`; Annual Compliance Report window remains 1 Jul 2026 – 30 Jun 2027 due 1 Jul – 30 Sep 2027 | Verified in `F2026N00951` as-made text, `api.prod.legislation.gov.au`, `austrac.gov.au` and `homeaffairs.gov.au` |
| ai-governance | `joint-select-committee-ai` | **Report tabled & committee extended.** Report *"Artificial Intelligence – the Australian way"* tabled in November 2026 (recommendations include a standing committee, AISI funding, proportionate risk-based AI standards with compliance/penalties, frontier-lab incident reporting & independent auditing, expanded Limited Use Protections, early model access for ASD/AISI, PSPF 002-2026 stocktake, international interoperability). On 23 Nov 2026 both Houses extended the committee until **1 March 2027** | Verified on `aph.gov.au` committee and report pages |
| ai-governance, privacy-cybersecurity | `C2026A00117` (*Online Safety Amendment (Digital Duty of Care) Act 2026*); `esafety-code-phases` | **Sch 1 & 4 in force 3 Dec 2026; Sch 2 & 3 commence 2 Dec 2027.** Sch 1 (incorporated in Online Safety Act Comp 5 **`C2026C00552`**, reg 15 Dec 2026) inserts Part 6A takedown/removal notices for apps/websites predominantly designed or used for generating fake nude material, expanded removal/link-deletion notices and increased penalties. Sch 2 introduces a statutory digital duty of care covering `"online services"`, **explicitly including generative AI services (`s 25B(1)(h)`)**, plus Privacy Act items 53–53A. Sch 3 repeals online content scheme industry codes and standards (Pt 9 Div 7) on **2 Dec 2027**. DTA AI Policy remains v2.1 (21 Oct 2026; 12-month v2.0 implementation window passed 15 Dec 2026) | Verified verbatim in `C2026A00117` as-made text, `api.prod.legislation.gov.au`, `esafety.gov.au` and `digital.gov.au` |
| ai-governance, corporations-governance | `asx-cgc-5th-edition` | **Approved and published December 2026.** ASX Limited Board approved the 5th edition (page modified 10 Dec 2026). Applies from the first day of a listed entity's first FY commencing on/after **1 July 2027** (early full voluntary adoption permitted for FYs from 1 Jan 2027); 4th edition remains operative until application date; Listing Rule 4.7.3 & Appendix 4G cease from 1 Jul 2027 (subject to regulatory approvals). Final 5th edition PDF has no standalone AI Recommendation, but commentary explicitly addresses AI in **Principle 2** (board packs / director judgment / safeguards for confidential and privileged information) and **Principle 7** (*"digital disruption, cyber-resilience, data and AI governance"* as material risk matters) | Verified on `asx.com.au` and final 5th edition PDF |
| corporations-governance | `C2026A00061`, `C2004A00818` (`C2026C00545`), `F2026L01670`, ASIC RG 280 | **Financial Reporting System Reform Act (`C2026A00061`) commenced 1 Dec 2026** (rectified as-made text confirms Royal Assent **6 July 2026**, resolving prior 6/7 July discrepancy): establishes **External Reporting Australia** (merging FRC, AASB, AUASB) and amends Corporations Act ss 9, 334, 336, 336A, 338, 1707E, incorporated in **Corporations Act Comp 150 (`C2026C00545`, reg 11 Dec 2026)**. Uncompiled commenced amendments also apply from **4 Dec 2026** (`C2025A00072` Sch 1 items 1–75: listed entity ownership disclosure & beneficial ownership tracing). *Corporations Amendment (Proprietary Company Thresholds) Regulations 2026* (**`F2026L01670`**, commenced **8 Dec 2026**) raise large proprietary thresholds to **$100m revenue / $50m gross assets** (100 employees unchanged) for FYs starting on/after **1 Jul 2027** (`reg 10.54.01`), narrowing Group 3 sustainability reporting. **ASIC RG 280 updated 10 Dec 2026** reflecting these thresholds and confirming AASB S1/S2 continue under External Reporting Australia. APRA CPS 510 remains 1 Jan 2024 standard in force | Verified in `C2026A00061`, `F2026L01670`, `C2025A00072`, `api.prod.legislation.gov.au`, ASIC RG 280 PDF and `apra.gov.au` |
| consumer-competition, commercial-drafting | `C2004A00109`, `F1996B01420`, `F2025L00753`, `F2026L01747` | CCA Comp 168 (`C2026C00486`, 27 Oct 2026) remains current (stale `C2026C00405` references updated in `official-source-register.md` and `drafting-source-and-control-method.md`; prospective `2027-01-01` `C2026A00121` & `2027-07-01` `C2026A00064`). *Competition and Consumer Regulations 2010* moved to **Comp 101 (`F2026C01330`, 5 Dec 2026, reg 15 Dec 2026)**. Merger Determination (`F2026C00002`) and Forms (`F2025L01604`) unchanged; `s 7-1` indexation formula verified verbatim (1 Jan 2027 GDP implicit price deflator to 3 d.p., rounded to nearest $100,000; ACCC published 2027 dollar figures blocked 403). New **`F2026L01747`** (*Exceptional Circumstances—Cyber Incidents Declaration 2026*, commenced 15 Dec 2026 for 6 months under s 95AE(1)) noted | Verified via `api.prod.legislation.gov.au` and as-made/compilation texts on `legislation.gov.au` |
| employment-fair-work | `C2009A00028`, `C2026A00062`, `F2026L01707`, `F2026L01733`, FWC/FWO/DEWR | Fair Work Act Comp 73 (`C2026C00355`) remains current, with prospective **1 Jan 2027** amendments (`C2026A00062` Sch 1 Pts 3–4 / `F2026N00915`: `s 40H` RTAG travel allowance & `s 15CA` road transport contractor high income threshold). **`F2026L01707`** (*Building Cooperative Workplaces Regulations 2026*, reg 10 Dec 2026) commenced Pt 1 on 11 Dec 2026 (`reg 1.08AA(3)` AWOTE steps) and commences Pt 2 on **1 Jan 2027** (`reg 1.08AB`: road transport contractor high income threshold = **4× contractor high income threshold**). **`F2026L01733`** (Endorsement No. 3 2026, commenced 11 Dec 2026) endorses NSW s 9A(1) declaration for Outer Western Sydney Alliance Incorporated. FWC `MS2024/3` marked "Determined: order made" with provisional draft orders published for comment in `MS2024/1–2`; gender undervaluation review marked concluded with phased implementation; AWR, Clerks WFH, FWO priorities, RTD and Closing Loopholes review unchanged; no non-compete Act enacted through Act No. 123 | Verified on `legislation.gov.au`, `fwc.gov.au`, `fairwork.gov.au` and `dewr.gov.au` |
| work-health-safety | Model WEL (`2026-12-01`), Cth WHS Regs `F2026C01261`, psychosocial codes | Model WHS Regulations Amendment (Workplace Exposure Limits) 2026 commenced **1 Dec 2026** (r 2); SWA amendments page also lists 8 Dec 2026 Cranes and Engineered Stone model amendments (texts unread). Cth WHS Regs 2011 (`F2011L02664`) moved to **Comp 29 (`F2026C01261`, 1 Dec 2026)** via `F2026L01508`; Cth WHS Act remains `C2024C00243` and Psychosocial Code `F2024L01380` `InForce`. Psychosocial codes partially verified: SA (commenced 19 Feb 2026), NSW (May 2021 + WHS Reg 2025 ss 55C–55D), WA (26 Aug 2022), VIC OHS Psychological Health Regs commenced; Dec 2025 model incident notification state enactments remain unconfirmed | Verified on `safeworkaustralia.gov.au`, `api.prod.legislation.gov.au`, `safework.sa.gov.au`, `safework.nsw.gov.au`, `worksafe.wa.gov.au` and `worksafe.vic.gov.au` |
| legal-research | Court AI protocol register (7 official instruments read in full) | **Upgraded to `read at the official source`:** `fcfcoa-pd-ai` (issued 29 May 2026, 9 pp), `fwc-genai-guidance-note` (published 24 Aug 2026, commences 20 Oct 2026, 9 pp), `sa-courts-guidelines` (commences 1 Jan 2026, 16 pp), and `vcc-guidelines` (PNCCV 1-2026, Version 1.0, 5 Jun 2026, DOCX via manual download — see below). **Newly added (and removed from `no_entry_at_snapshot`):** `vcat-pnvcat-11` (effective 22 Dec 2025, 6 pp), `tassc-genai-guidelines` (commences 21 Oct 2026, 6 pp), and `mcv-ai-guidelines` (issued 19 Oct 2026, 4 pp). Already-read NSW/VIC/WA/ART/FCA/QCAT instruments re-verified unchanged (`art-gen-ai-pd-2026` cover heading note updated; `qcat-pd-10-2025` refreshed from manual download). Only `qld-courts-non-lawyer-guidelines` remains unread in the register (no paragraph refs) | Verified against official PDFs/DOCX on `fcfcoa.gov.au`, `fwc.gov.au`, `vcat.vic.gov.au`, `courts.sa.gov.au`, `supremecourt.tas.gov.au`, `mcv.vic.gov.au`, `countycourt.vic.gov.au` and `qcat.qld.gov.au` |
| litigation-deadlines | `C2026A00110` (`art.json`), `sa-courts.json`, `qld-courts.json`, `qcat.json`, holidays | **`C2026A00110`** (*Administrative and Judicial Review Legislation Amendment Act 2026*, Parts 1–7 & 9–11 commenced **27 Nov 2026**; Parts 8 & 12 by Proclamation / default 1 Jun 2027): excludes **24 Dec – 14 Jan** from the 28-day reasons/documents period in ART Act `ss 23(2), 25(2)` and Child Support `s 93(3)` (excl. Migration Act `s 500(6L)`), fixes a 28-day ART limit in TAA `s 14ZZC(1A)` for `s 14ZX(2)` refusals, and does not alter Migration Act `ss 477/477A`. Updated ART Act (`C2026C00529` Comp 6) and Migration Act (`C2026C00522` Comp 173) in `art.json`. **Resolved `sa-lia-reckoning-of-time` to `verified`** from authorised SA PDF (`2021.36.auth.pdf`, version `20.11.2025`, ss 3, 4, 44, 46); SA UCR History of Amendment updated to `No 17` (15 Sep 2026; rr 2.2, 65.1, 214.1 unchanged). Updated QLD UCPR reprint (`2026-11-30`) and QCAT Act reprint (`2026-10-22`); VIC/WA/TAS/NT rule versions re-verified unchanged (`vic-scr-appearance-after-service` & `wa-rsc-appearance-after-service` stay pending). All 8 holiday tables end **`2027-12-31`** (ACT/QLD/SA/WA already publish 2028 dates; NSW is 2026–2027 only; NT/TAS/VIC blocked 403) | Verified on `legislation.gov.au`, `legislation.sa.gov.au`, `courts.sa.gov.au`, `legislation.qld.gov.au`, `legislation.vic.gov.au`, `legislation.wa.gov.au`, `legislation.tas.gov.au` and `legislation.nt.gov.au` |

## Live publisher URL checks (legal-research harness)

Verified on 16 December 2026 for the official judgment verifier skills:

- `https://www.fcfcoa.gov.au/judgments` (HTTP 200; division filter query
  `?field_judgment_type_target_id=` verified for divisions `186`/`187`/`188`/`189`)
  and `https://www.fcfcoa.gov.au/search` (note: `/search?search_api_fulltext=...`
  returned an Akamai interstitial bot challenge on 16 December 2026; documented
  fail-closed `UNVERIFIABLE` without bypass).
- `https://www.hcourt.gov.au/cases-and-judgments/judgments` (HTTP 200;
  collections `judgments-1998-current`, `1-clr-100-clr`, `unreported-judgments`,
  `single-justice-judgments`; `?keywords=` query verified live).
- `https://www.caselaw.nsw.gov.au/search/advanced` (HTTP 200 on GET; HTTP 405
  on HEAD).

## Browser-verification follow-up (16 December 2026)

A follow-up pass checked all 24 URLs that failed direct automated HTTP fetches
using a read-only browser session (without clicking, solving or bypassing any
Cloudflare or bot gate). **15 of 24 loaded cleanly**, leaving **9** still
gated, moved (404) or non-HTML/empty:

- **Loaded cleanly (15):**
  - **OAIC Privacy Codes Register** (`https://www.oaic.gov.au/privacy/privacy-registers/privacy-codes/privacy-codes-register`): confirms four registered codes including *Privacy (Children's Online Privacy) Code 2026* (`Registered: 10 December 2026`, `In force: from 10 December 2027`).
  - **OAIC APP Guidelines Chapter 1** (`.../chapter-1-app-1-open-and-transparent-management-of-personal-information`): confirms Version 2.0 (`Updated: 30 September 2026`) covering APP 1.7–1.9 and linking Ch 1 v2.0 PDF, Flowchart PDF and two Fact Sheet PDFs.
  - **ACCC (4 pages):** Merger thresholds page still shows 1 January 2026 base figures (`$200m/$50m/$250m`, `$500m/$10m`, `$2m` exclusion) with **no 2027 indexed dollar figures published yet**; Merger guidance page lists dated guides (waivers `5 Aug 2026`, enforcement fact sheet `8 Oct 2026`, FAQ `26 Oct 2026`); Environmental claims guide remains `12 Dec 2023` (flagging the `28 Mar 2026` `$100m` penalty update); Priorities URL redirects to `accc-strategy-and-priorities` (**ACCC Strategy 2026-29**).
  - **PM&C Office of AI** (`https://www.pmc.gov.au/domestic-policy/office-ai`): latest news remains `13 November 2026` (*"AI standards shaped by Australians"*); no exposure draft or Bill announced.
  - **Federal Court `GPN-AI`** (`.../practice-notes/gpn-ai`): full HTML verified unchanged (`16 April 2026`, Mortimer CJ).
  - **County Court of Victoria Practice Notes** (`https://www.countycourt.vic.gov.au/practice-notes`): rendered JS SPA lists *Use of Artificial Intelligence by Court Users Practice Note* (`DOCX, 1.15 MB`) and *The use of Artificial Intelligence (AI) by Judicial Officers Guidelines* (`DOCX, 690.23 KB`), both **Updated `9 June 2026`** (DOCX files still unread).
  - **ACT *Court Procedures Rules 2006*** (`https://www.legislation.act.gov.au/sl/2006-29/`): `In Force`, **Current version `R73`, Effective `1 August 2026`** (`SL2026-11`).
  - **WorkSafe QLD Psychosocial Code** (`.../managing-the-risk-of-psychosocial-hazards-at-work-code-of-practice-2022`): **amended effective `1 September 2026`** (updated dispute/issue resolution processes and timeframes, and amended sexual harassment provisions).
  - **WorkSafe TAS Psychosocial Code** (`.../managing-psychosocial-hazards-at-work`): effective in Tasmania on and from **`4 January 2023`** (page updated `2024-09-19`).
  - **Public holiday hubs (TAS, NT, VIC):** WorkSafe TAS (`2026–2029` tables), NT (`2026–2028`), and Business Victoria (`2026–2028` links) all loaded cleanly and confirm 2028 dates are published for the upcoming 2028 holiday expansion pass.

## Manual download ingestion (16 December 2026)

Three official documents downloaded by the user from sites that blocked or did
not expose text to automated fetches were verified verbatim on 16 December 2026
(copies not stored in the repository):

- **NSW *Work Health and Safety Act 2011* No 10 (`act-2011-010.pdf`, certified
  by NSW Parliamentary Counsel, current version for `1 July 2026` to date,
  file last modified `11 November 2026`, accessed `16 December 2026`):**
  - Confirmed **`s 26A`** (*Duty of persons conducting business or undertaking—code
    of practice*, p. 37) is **in force**: a PCBU must either comply with a
    Minister-approved code of practice or manage hazards and risks in a
    different way providing an equivalent or higher standard of health and
    safety.
  - Confirmed **Part 3 Incident notification (`ss 35–39`)** does **not** include
    `s 39A` or the December 2025 model incident notification amendments.
  - Cover status notes uncommenced amendments by the *Work Health and Safety
    Amendment (Digital Work Systems) Act 2026* No 5 (Sch 1[1]–[6], [8] and [10])
    and *Work Health and Safety Amendment (Industrial Manslaughter) Act 2024*
    No 43 (Sch 1[4] omitting `s 229B(3)`), and references the *Statute Law
    (Miscellaneous Provisions) Bill (No 3) 2026*.
- **County Court of Victoria *Practice Note PNCCV 1-2026: The Use of Artificial
  Intelligence by Court Users* (`use-artificial-intelligence-court-users-practice-note.docx`,
  Version `1.0`, `5 June 2026`, authorised by Chief Judge Chambers; listed on
  `countycourt.vic.gov.au/practice-notes` as updated `9 June 2026`):**
  - Read in full and upgraded `vcc-guidelines` in
    `court-ai-protocol-register.json` to `read at the official source`:
    applies across all Divisions and all Court users; supersedes the 3 July 2024
    *Guidelines for Litigants*; informed by the eight VLRC principles;
    distinguishes `public AI` from `closed AI`; prohibits confidential/sensitive
    or suppressed material in public AI and requires terms/settings verification
    for closed AI; no outright ban on evidence preparation but requires witness
    own knowledge/words and expert code compliance (Form 44A / PNCR 1-2025 /
    PNCR 1-2017); mandates verification with meaningful human control (one AI
    tool cannot verify another) and readiness to identify AI-produced portions
    and verification steps if directed.
- **QCAT *Practice Direction No. 10 of 2025: Accuracy of References in
  Submissions* (`qcat-practice-direction-10-of-2025-accuracy-of-references-in-submissions.pdf`,
  issued `17 October 2025`, Hon Justice Kerri Mellifont, President):**
  - Re-verified verbatim (`paras 1–18`) and refreshed `qcat-pd-10-2025` in
    `court-ai-protocol-register.json`: named individual practitioner responsible
    person for written submissions and oral advocates (paras 5–7), mandatory
    reference verification and professional judgment (paras 9–13), Legal
    Services Commissioner referral / personal costs show-cause risk (para 14),
    and self-represented litigant pointer to the non-lawyers Gen AI guidelines
    updated `15 September 2025` (paras 15–17).
- **WorkSafe WA WEL page (`https://www.worksafe.wa.gov.au/workplace-exposure-limits`):**
  Confirmed the page also rendered blank in the user's own browser on
  16 December 2026 (not an automation-only block).

## Remaining blocked, moved (404) or unreadable official URLs

- **Cloudflare bot gates (1 active + NSW UCPR):**
  - `https://www.courts.qld.gov.au/courts/supreme-court/practice-directions` (redirects to `squizadmin.justice.qld.gov.au/...` with `Attention Required! | Cloudflare` — QSC PD 5 of 2025 & QSC PD 2 of 2026 Christmas holidays; also blocked the user on Cloudflare)
  - `https://legislation.nsw.gov.au/` (`Just a moment...` Cloudflare challenge — NSW WHS Act `act-2011-010` resolved via manual download above; NSW UCPR `sl-2005-0418` remains last verified from the 16 November 2026 downloaded PDF)
- **Blank publisher page (1):**
  - `https://www.worksafe.wa.gov.au/workplace-exposure-limits` (rendered blank in both the read-only browser and the user's own browser on 16 December 2026)
- **Moved / 404 URLs on official publishers (4 active + 1 superseded — not bot-blocked; need updated official paths if tracked):**
  - `https://www.courts.qld.gov.au/courts/district-court/practice-directions` (404 — QDC PD 12 of 2025 & QDC PD 2 of 2026)
  - `https://www.worksafe.qld.gov.au/laws-and-compliance/workplace-exposure-limits` (404)
  - `https://worksafe.nt.gov.au/laws-and-compliance/codes-of-practice` (404)
  - `https://www.worksafe.act.gov.au/health-and-safety-portal/safety-topics/mental-health/psychosocial-hazards` (404)
  - *(Superseded)* `https://www.oaic.gov.au/privacy/privacy-legislation/the-privacy-act/privacy-act-reforms/childrens-online-privacy-code` (404 — superseded by OAIC Privacy Codes Register verified above)

Additional items not re-verified in this pass: AUSTRAC professional designated
services content diff vs registry; Kmart ART review, Bunnings appeal / neutral
citation `[2026] ARTA 130`, *ASIC v Bekier* appeal status; cyber regime
registry end-to-end; APRA draft CPS 510 consultation page; Fair Work Act Div
10A text (`payday-super-fwa-2026`), FWO flexible working page, QLD positive
duty; SWA 8 December 2026 Cranes / Engineered Stone model WHS amendments; OAIC
Chapter 1 / ADM fact sheet PDFs.

## `lawCheckedOn` assessment

Zero `catalog.json` areas were advanced in this pass. Every area still has
remaining blocked/unverified primary sources listed above, and all 17 areas
remain within the 183-day currency window (71–147 days remaining as at
16 December 2026).

## Next steps

- **Scheduled 1 January 2027 pass:**
  - Flip WA PRIS Part 2 Div 6 serious data breach reporting from enacted future
    to commenced (`state-territory-coverage.json` and
    `state-territory-breach-map.md`).
  - Verify Privacy Act compilation incorporating `C2024A00128` (APP 1.7–1.9)
    and `C2026A00072` (`s 33C(1)(h)` and `APP 7.8(aa)`).
  - Verify Fair Work Act and Regulations commencement of the road transport
    contractor high income threshold (`C2026A00062` s 15CA and `F2026L01707`
    reg 1.08AB = 4× contractor high income threshold).
  - Verify ACCC 2027 indexed merger threshold dollar figures (`F2026C00002`
    s 7-1) and `C2026A00121` CCA compilation.
- **Early 2027 pass:**
  - Expand all eight `references/holidays/*.json` tables to cover **2028**
    (all currently end `2027-12-31`, including WA's *Public and Bank Holiday
    Amendment Act 2026* schedule changes from 2028).
  - Review the extended Joint Select Committee on AI final report (due 1 March
    2027) and any AML/CTF Amendment Act 2026 Schedule 2 compilation (commences
    24 December 2026).
  - Locate updated paths or download the remaining blocked/404 documents (QLD
    Supreme/District Court PDs, NSW UCPR, OAIC Chapter 1 / ADM PDFs, NT/ACT
    psychosocial code pages) if advancing `lawCheckedOn` ahead of the 183-day
    limit (earliest areas reach 183 days on 25 February 2027).
