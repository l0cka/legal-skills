<!-- GENERATED FILE - do not edit. Built from each SKILL.md description by
     scripts/generate_registry.py -->

# Skill map

Every skill the router may name, grouped by practice area. The description
is the skill's own trigger text: what it does, when to use it and when not to.

## Getting Started (`getting-started`)

- **`setup`** — Set up Legal Skills for a practice: asks role, jurisdictions and areas, drafts needed profiles from starters, and saves where chosen. Run by typing it; never approves a profile.
- **`start`** — Start work on a matter: plans which Legal Skills to run in order with human decisions, then steps through with your go-ahead. Run by typing it; never answers the legal question itself.
- **`check-citations`** — Check every case citation, statute reference and quoted passage in a draft against official publishers in one status table. Run by typing it; never marks a reference verified itself.
- **`preflight-filing`** — Pre-flight check for a draft heading to an Australian court or tribunal: runs court AI protocol, citation verification and AGLC4 audit in one report. Run by typing it; never clears a filing.
- **`help`** — Show what Legal Skills covers, the practice areas, what to type for common tasks and which profiles this session has. Run by typing it; gives no legal advice.

## Australian AI Governance (`ai-governance`)

- **`assess-board-ai-oversight`** — Board and director-duty exposure from AI under the Corporations Act. Use for board AI policies and packs. For general duties use `$assess-director-duties-governance`. Never concludes breach or compliance.
- **`check-ai-guidance-alignment`** — Assess AI governance docs against Australian voluntary guidance (AI Adoption, Voluntary AI Safety Standard, ISO/IEC 42001). For binding law use `$map-ai-regulatory-obligations`. Never certifies compliance.
- **`configure-ai-governance-profile`** — Set up or update the AI-governance profile (entity type, sector, governing documents) the AI skills run against. Use for first setup or changes. For all-area setup use `$setup`. Never approves the profile.
- **`map-ai-regulatory-obligations`** — Which Australian instruments bind a described AI use case; pending ones are watch items. Use for AI adoption and procurement. For privacy depth use `$assess-ai-privacy-cybersecurity-use-case`. Not for the EU AI Act.
- **`track-ai-regulatory-developments`** — Check changes on the Australian AI regulatory watch list against primary sources. For current duties use `$map-ai-regulatory-obligations`. Never treats a pending instrument as law.
- **`triage-government-ai-use-case`** — Route a government AI use case to its assurance track - Commonwealth DTA policy or a state or territory framework. Use for government AI adoption. For private-sector duties use `$map-ai-regulatory-obligations`.

## Australian AML/CTF (`aml-ctf`)

- **`configure-aml-ctf-practice-profile`** — Set up or update an Australian legal practice's tranche 2 AML/CTF profile. Use before AML/CTF workflows. To test services use `$map-designated-services`. Never decides designation or approves the profile.
- **`map-designated-services`** — Whether an Australian legal practice's services are designated services under AML/CTF tranche 2. Use when a service line may trigger obligations. For reports use `$map-reporting-obligations`. Never decides enrolment.
- **`map-reporting-obligations`** — Map AML/CTF reporting duties for a legal practice (SMRs, tipping-off, LPP). For service coverage use `$map-designated-services`. Never decides suspicion or drafts a report.
- **`review-aml-ctf-program`** — Issue-spot a legal practice's AML/CTF program, risk assessment, policies, governance and CDD design. Use for gap reviews. For service coverage use `$map-designated-services`. Never certifies compliance.
- **`track-aml-ctf-developments`** — AML/CTF watch register checked on demand - what changed, is pending or now binds. Use for horizon reviews. For program gaps use `$review-aml-ctf-program`. Never treats a pending instrument as in force.

## Australian Commercial Drafting (`commercial-drafting`)

- **`configure-drafting-profile`** — Set up or update the profile for first-draft Australian commercial docs (party, state, style, positions). For review use `$configure-review-playbook`. Never approves the profile.
- **`draft-nda`** — Prepare a first-draft mutual or one-way Australian NDA for lawyer review. Use when an NDA must be drafted. To triage a received NDA use `$triage-inbound-nda`. Never approves execution.
- **`draft-privacy-policy`** — Draft an Australian private-sector privacy policy from evidenced data practices with an APP 1.4 map. For issues use `$assess-australian-privacy-issues`. Never invents practices or publishes.
- **`draft-services-agreement`** — Draft a B2B services or contractor agreement and SOW for lawyer review. Use for a first draft. For classification use `$assess-employee-vs-contractor`. Never approves execution.
- **`draft-website-terms`** — Prepare first-draft Australian SaaS or subscription website terms for consumers and small businesses. Use when drafting terms. To screen clauses use `$check-unfair-contract-terms`. Never publishes.
- **`review-draft-against-checklist`** — Review our own Australian commercial draft for missing clauses, undefined terms, broken references and UCT risk. Counterparty draft: `$review-commercial-agreement`. Never certifies enforceability.

## Australian Consumer & Competition (`consumer-competition`)

- **`assess-cartel-and-rpm-risk`** — Issue-spot Australian cartel, RPM, exclusive dealing and market-power risk. Use for competitor contacts and distribution restraints. For mergers use `$map-merger-notification`. Never concludes an offence occurred.
- **`assess-consumer-guarantees`** — Australian Consumer Law guarantees, remedies and warranty documents. Use for defects and refund disputes. For unsafe goods use `$map-product-safety-obligations`. Never decides entitlement.
- **`configure-consumer-competition-profile`** — Set up or validate the business profile the consumer and competition skills run against. Use for scope and approval controls. For all-area setup use `$setup`. Never approves the profile.
- **`map-merger-notification`** — Assess mandatory Australian merger notification thresholds, exemptions and waivers before signing or closing. For cartels use `$assess-cartel-and-rpm-risk`. Never lodges or approves closing.
- **`map-product-safety-obligations`** — Map Australian product safety standards, bans, recalls and mandatory 2-day reporting. For consumer guarantees use `$assess-consumer-guarantees`. Never executes a recall or files a report.
- **`review-marketing-claims`** — Review Australian marketing, environmental, comparative and pricing claims, incl. drip pricing. Use before a campaign. For terms use `$check-unfair-contract-terms`. Never certifies claims or publishes advertisements.
- **`track-accc-developments`** — ACCC watch register checked on demand for changed merger, consumer, competition and safety positions. Use for horizon reviews. For consumer duties use `$assess-consumer-guarantees`. Not an unattended monitor.

## Australian Contract Review (`contract-review`)

- **`build-negotiation-redline-memo`** — Draft an Australian contract negotiation memo (current/proposed text, rationale, fallbacks) after review. To review use `$review-commercial-agreement`. Never sends or alters a live document.
- **`check-costs-disclosure`** — Review an Australian engagement letter or costs disclosure against Legal Profession Uniform Law (NSW, Vic, WA) s 174 hooks and flag non-LPUL states. For MSAs use `$review-commercial-agreement`. Never certifies compliance.
- **`check-unfair-contract-terms`** — Screen contract terms for unfair-contract-terms risk under the ACL or ASIC Act. Use for consumer and small-business standard forms. For whole contracts use `$review-commercial-agreement`. Never declares a term invalid.
- **`configure-review-playbook`** — Set up or update a contract-review playbook (positions, fallbacks, approval thresholds). For drafting use `$configure-drafting-profile`. Never invents firm positions or approves the playbook.
- **`review-commercial-agreement`** — Review an Australian MSA, SaaS, supply or services agreement against approved positions. Use for inbound contracts. For NDAs use `$triage-inbound-nda`. Never silently rewrites or approves execution.
- **`review-limitation-and-indemnity-regime`** — Review caps, exclusions, indemnities, insurance and proportionate liability in an Australian contract. Full review: `$review-commercial-agreement`. Never assumes contracting out is permitted.
- **`track-contract-renewals`** — Register of contract renewal and notice dates and auto-renewal risks. Use for a portfolio or impending renewal. For litigation dates use `$maintain-deadline-register`. Never sends notices or updates live diaries.
- **`triage-inbound-nda`** — Triage a received Australian NDA as green, yellow or red against a playbook. Use for inbound NDAs. To draft an NDA use `$draft-nda`. Never clears execution or certifies enforceability.

## Australian Corporations Governance (`corporations-governance`)

- **`assess-director-duties-governance`** — Issue-spot Australian director and officer duty risks (authority, care, reliance, conflicts, solvency). For WHS use `$assess-officer-due-diligence`. Never concludes breach, validity or solvency.
- **`configure-corporations-governance`** — Set up or update an Australian company's governance profile (entity, docs, board authority, delegations). For all-area setup use `$setup`. Never approves the profile.
- **`maintain-corporations-governance-calendar`** — Source-linked governance calendar for an Australian company - meetings, records, notices and reporting. For litigation dates use `$maintain-deadline-register`. Never submits filings or sends notices.
- **`prepare-board-decision-record`** — Draft board papers, resolutions or minutes extracts from verified law and evidence. For duties use `$assess-director-duties-governance`. Never invents attendance, votes or reasons, or circulates docs.
- **`respond-regulatory-notice`** — Triage an Australian compulsory regulatory notice or subpoena (ASIC, ACCC s 155, ATO s 353-10, OAIC, FWO) - power, deadline, secrecy and LPP hold. For privilege logs use `$build-privilege-log`. Never responds to a regulator.
- **`review-corporations-governance-framework`** — Review a company's governance framework against Corporations Act requirements. Use for authority, delegations, conflicts and records. For a decision use `$assess-director-duties-governance`. Never certifies compliance.

## Australian Employment & Fair Work (`employment-fair-work`)

- **`assess-discrimination-and-positive-duty`** — Map discrimination and positive-duty exposure under Cth, NSW, Vic and Qld law. For psychosocial risk use `$review-psychosocial-risk-controls`. Never determines liability or certifies compliance.
- **`assess-employee-vs-contractor`** — Issue-spot employee vs contractor classification and sham contracting under the Fair Work Act. To draft use `$draft-services-agreement`. Never classifies conclusively from an ABN or label.
- **`assess-restraint-of-trade`** — Issue-spot employment restraints under common law, NSW legislation and non-compete reforms. Use for exit or clause reviews. For other terms use `$review-employment-contract`. Never certifies enforceability.
- **`assess-termination-exposure`** — Issue-spot dismissal or redundancy exposure (unfair dismissal, general protections, notice). For pay use `$map-fair-work-obligations`. Never concludes a dismissal was unfair.
- **`compute-underpayment-exposure-framework`** — Build an Australian underpayment exposure framework from entitlements, payroll records and limitations. For entitlements use `$map-fair-work-obligations`. Never invents award rates or final liability.
- **`configure-employment-profile`** — Set up or update the employer profile for Fair Work skills (coverage, size, awards, agreements). For all-area setup use `$setup`. Never decides coverage or approves the profile.
- **`map-fair-work-obligations`** — Map Fair Work Act, NES, award and agreement rules for an employment arrangement. For contracts use `$review-employment-contract`. Never concludes award coverage or calculates pay.
- **`review-employment-contract`** — Review an Australian employment contract against the NES, award coverage, set-off, IP, termination and fixed-term limits. Use for onboarding. For restraints use `$assess-restraint-of-trade`. Never certifies compliance.
- **`review-workplace-policy`** — Review workplace policies against Fair Work Act hooks (right to disconnect, flexible work, leave, delegates). For contracts use `$review-employment-contract`. Never certifies compliance or drafts text.
- **`track-fair-work-developments`** — Fair Work watch register checked on demand, incl. the Annual Wage Review and indexed thresholds. Use for horizon reviews. For duties use `$map-fair-work-obligations`. Never treats a pending instrument as law.

## Australian Estate Planning (`estate-planning`)

- **`assemble-nsw-estate-documents`** — Draft a NSW will, enduring power of attorney and guardianship from approved precedents. Use for solicitor-led matters. For Queensland use `$assemble-qld-estate-documents`. Not for trusts or probate.
- **`assemble-qld-estate-documents`** — Draft a Queensland will and enduring power of attorney from approved precedents. Use for solicitor-led matters. For NSW use `$assemble-nsw-estate-documents`. Not for trusts or probate.
- **`assemble-vic-estate-documents`** — Draft a Victorian will, enduring power of attorney and medical treatment decision maker from approved precedents. Use for solicitor-led matters. For NSW use `$assemble-nsw-estate-documents`. Not for trusts or probate.

## Australian Legal Research (`legal-research`)

- **`check-act-legislation`** — Verify ACT legislation on legislation.act.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-commonwealth-legislation`** — Verify Commonwealth Acts and instruments on the Federal Register of Legislation (status, date compilation, text). For changes over time use `$trace-commonwealth-legislative-change`.
- **`check-court-ai-protocol`** — Find which Australian court or tribunal generative AI practice note applies before filing AI-assisted evidence or submissions, incl. bans and disclosure. For AI governance use `$check-ai-guidance-alignment`.
- **`check-northern-territory-legislation`** — Verify NT legislation on legislation.nt.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-nsw-legislation`** — Verify NSW legislation on legislation.nsw.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-queensland-legislation`** — Verify Queensland legislation on legislation.qld.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-south-australia-legislation`** — Verify SA legislation on legislation.sa.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-tasmania-legislation`** — Verify Tasmanian legislation on legislation.tas.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-victoria-legislation`** — Verify Victorian legislation on legislation.vic.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`check-western-australia-legislation`** — Verify WA legislation on legislation.wa.gov.au (status, date version, text match). For Commonwealth law use `$check-commonwealth-legislation`.
- **`format-aglc4-citations`** — Draft, convert and correct Australian legal citations and bibliographies in AGLC4. Use for footnotes, pinpoints and citation audits. To verify that a source exists use `$check-citations`. Does not verify sources.
- **`route-case-citation`** — Use first to verify any Australian case citation or authority, incl. possibly fabricated ones. Identifies the court and routes to its verifier. For quotes use `$verify-case-quote`. Not for treatment.
- **`trace-commonwealth-legislative-change`** — Trace what changed in a Commonwealth provision between two dates, which amendment and when commenced. Use for amendment history. For one date use `$check-commonwealth-legislation`. Not for Bills or State law.
- **`verify-case-quote`** — Verify a quoted Australian judgment passage against the official publisher, with paragraph pinpoint. Use after citation verification. For citations use `$route-case-citation`. Not for paraphrase.
- **`verify-federal-judgment`** — Verify a Federal Court or FCFCOA decision at its official publisher (FCA, FCAFC, FedCFamC, FCCA, FamCA, FCR). Use via `$route-case-citation`. For High Court use `$verify-hca-judgment`. Not for treatment.
- **`verify-hca-judgment`** — Verify a High Court decision on hcourt.gov.au (HCA, CLR, ALJR). Use via `$route-case-citation`. For Federal Court use `$verify-federal-judgment`. Not for case treatment.
- **`verify-nsw-judgment`** — Verify a NSW court or tribunal decision on NSW Caselaw (NSWSC, NSWCA, NSWDC, NSWCAT, NSWLR). Use via `$route-case-citation`. For Qld use `$verify-qld-judgment`. Not for treatment.
- **`verify-qld-judgment`** — Verify a Queensland court or tribunal decision on Queensland Judgments (QSC, QCA, QDC, QCAT, Qd R). Use via `$route-case-citation`. For NSW use `$verify-nsw-judgment`. Not for case treatment.
- **`verify-sa-judgment`** — Verify a South Australian court or tribunal decision at courts.sa.gov.au (SASC, SASCA, SADC, SACAT, SASR). Use via `$route-case-citation`. For WA use `$verify-wa-judgment`. Not for case treatment.
- **`verify-tribunal-judgment`** — Verify a Commonwealth tribunal decision at its official site - Fair Work Commission (FWC, FWCFB, FWCA) or ART (ARTA). Use via `$route-case-citation`. For courts use `$verify-federal-judgment`.
- **`verify-wa-judgment`** — Verify a Western Australian court or tribunal decision at the WA eCourts Portal (WASC, WASCA, WADC, WASAT, WAR). Use via `$route-case-citation`. For NSW use `$verify-nsw-judgment`. Not for treatment.

## Australian Litigation Deadlines (`litigation-deadlines`)

- **`compute-procedural-deadlines`** — Compute candidate Australian civil court deadlines from a lawyer-supplied trigger date, never by model arithmetic, and fail closed on criminal, foreign, discretionary or contested triggers. For limitations use `$map-limitation-periods`.
- **`configure-litigation-deadline-profile`** — Set up or update the litigation-deadlines profile (forums, confirmer, diary system). To compute use `$compute-procedural-deadlines`. Never computes a date or approves the profile.
- **`maintain-deadline-register`** — Deadline register for one civil litigation matter - each entry's rule, trigger and confirmation status. Use to track a matter's dates. To compute use `$compute-procedural-deadlines`. Never confirms a date.
- **`map-limitation-periods`** — Map a civil cause of action to candidate limitation periods across Australian jurisdictions, flagging extensions. For court steps use `$compute-procedural-deadlines`. Never fixes accrual or binding dates.
- **`map-tribunal-review-deadlines`** — Compute candidate tribunal/merits-review deadlines (ART, NCAT, QCAT, VCAT), never by model arithmetic. For court steps use `$compute-procedural-deadlines`. Never concludes a period has expired.
- **`verify-deadline-basis`** — Verify court-rule and public-holiday tables behind deadline skills against official publishers. To compute use `$compute-procedural-deadlines`. Never computes dates.

## Australian Privacy & Cybersecurity (`privacy-cybersecurity`)

- **`assess-ai-privacy-cybersecurity-use-case`** — Assess an AI use case for Australian privacy and cybersecurity suitability - data flows, harms, vendors, controls. Use for AI intake, procurement and PIAs. For AI duties use `$map-ai-regulatory-obligations`.
- **`assess-australian-data-breach`** — Triage a suspected Australian data breach or cyber incident for lawyers: facts, regimes, clocks, actions. Obligations table only: `$map-australian-cyber-incident-obligations`. Never decides whether to notify.
- **`assess-australian-privacy-issues`** — Spot Australian privacy issues in facts, contracts, policies or data maps as a source-linked issue matrix. Which law applies: `$route-australian-privacy-jurisdiction`. Never gives a final opinion.
- **`assess-automated-decision-transparency`** — Privacy transparency duties for automated and AI-assisted decisions, incl. APP 1.7 to 1.9 from 10 December 2026 and WA PRIS. Use for decision inventories. For wider privacy use `$assess-australian-privacy-issues`.
- **`assess-statutory-privacy-tort`** — Screen facts against the Privacy Act statutory tort for serious privacy invasions (surveillance, scraping, deepfakes, health/location). Other privacy: `$assess-australian-privacy-issues`.
- **`check-australian-privacy-principles`** — Verify APPs, coverage, exemptions, codes and pending amendments from official sources whenever a workflow relies on an APP analysis. Issue spotting: `$assess-australian-privacy-issues`. No case law.
- **`map-australian-cyber-incident-obligations`** — Map concurrent Australian cyber, data breach, ransomware payment, SOCI and sector reporting duties by trigger and clock. Full incident triage: `$assess-australian-data-breach`.
- **`route-australian-privacy-jurisdiction`** — Route Australian privacy, health information, data breach, surveillance and workplace monitoring issues to Commonwealth, State and Territory regimes that may apply. Issue spotting: `$assess-australian-privacy-issues`.

## Australian Work Health & Safety (`work-health-safety`)

- **`assess-notifiable-incident`** — Urgent triage for an Australian workplace death or serious injury: candidate notifiable incident, regulator, clock and site preservation. Cyber incident: `$assess-australian-data-breach`. Never decides notice.
- **`assess-officer-due-diligence`** — Review officer WHS due diligence evidence element by element, with gaps and board questions. For a fresh incident use `$assess-notifiable-incident`. Never concludes due diligence was met.
- **`map-whs-duties`** — Who holds which WHS duties on a worksite or contractor arrangement under the model WHS Act or Victoria's OHS Act. Use for multi-party sites. For officers use `$assess-officer-due-diligence`. Never concludes a breach.
- **`review-psychosocial-risk-controls`** — Gap-check psychosocial risk controls against WHS regulations and codes of practice. For discrimination use `$assess-discrimination-and-positive-duty`. Never certifies compliance or investigates complaints.
- **`track-whs-developments`** — WHS watch register checked on demand, incl. each jurisdiction's adoption of model WHS law changes. Use for horizon reviews. For duties use `$map-whs-duties`. Never treats a Bill or draft code as law in force.

## Legal Evidence Workflows (`evidence-workflows`)

- **`build-document-index`** — Build a source-linked numbered Word document index for litigation, disclosure or court books. For dated events use `$build-evidence-chronology`. Never decides relevance, privilege or admissibility.
- **`build-evidence-chronology`** — Source-linked evidence chronology as a Word file, keeping exact date wording, conflicts and gaps. Use for litigation and disputes. For an index use `$build-document-index`. Never decides credibility, weight or merits.
- **`build-privilege-log`** — Draft a privilege log as a Word file, one row per document with claimed basis and waiver flags. Use for discovery and subpoenas. For an index use `$build-document-index`. Never decides that privilege exists or is lost.
- **`map-evidence-inconsistencies`** — Map where matter documents agree, diverge or are silent per fact, as a Word file. Use for witness prep. For chronologies use `$build-evidence-chronology`. Never decides which account is right.

## Legal Triage (`triage`)

- **`configure-legal-triage`** — Set up or update a CLC triage profile (scope, urgency pathways, eligibility, referrals). To triage use `$triage-legal-enquiry`. Never invents centre policy or approves the profile.
- **`triage-legal-enquiry`** — Provisional CLC enquiry triage record under an approved profile - urgency, issue, referral. Use by authorised staff. For routing use `$route-legal-fact-pattern`. Not a public chatbot; never gives advice.

## Legal Cognitive Sparring (`cognitive-sparring`)

- **`clarify-burden-and-standard`** — For a lawyer's own case: who bears the burden, to what standard, and what evidence meets it on their facts. For hidden premises use `$map-assumptions`. Never invents a standard or decides it is met.
- **`drill-oral-advocacy`** — Hostile bench questions or an opening or closing drill for a lawyer, scored on clarity, concessions, recovery. For a judge's reaction use `$role-play-decision-maker`. Never predicts a ruling.
- **`find-blind-spots`** — Gaps in a lawyer's analysis: unaddressed questions, facts, parties, procedures, authorities, as must-check or nice-to-have. For premises use `$map-assumptions`. Never invents authority.
- **`map-assumptions`** — Use when a lawyer wants the stated and hidden assumptions behind a view surfaced, ranked and tested. For unaddressed issues use `$find-blind-spots`. Never fills a gap from memory.
- **`oppose-as-counsel`** — Argue the other side with the strongest counters a lawyer must answer, speculation labelled. For a judge's view use `$role-play-decision-maker`. Never advises the other side or invents a citation.
- **`pressure-test-argument`** — Sparring for a lawyer's own argument: stress-test it for weak premises, leaps, missing authorities and adverse facts. For the other side use `$oppose-as-counsel`. Never gives final advice or invents a citation.
- **`pressure-test-strategy`** — Challenge a lawyer's forum, timing, settlement and escalation choices for unstated risks. For arguments use `$pressure-test-argument`. Never files or contacts a counterparty.
- **`red-team-evidence`** — Challenge the evidence behind a lawyer's position on provenance, hearsay, weight and gaps. For the argument itself use `$pressure-test-argument`. Never decides admissibility or invents a source.
- **`role-play-decision-maker`** — Use when a lawyer wants a named judge, tribunal member or regulator played: what would persuade or fail. For rehearsal use `$drill-oral-advocacy`. Never predicts an outcome as certain.
- **`simplify-without-losing-precision`** — Restate a position in plain language a client could follow, then flag what simplifying hid, for a lawyer. To quiz the lawyer use `$test-understanding`. Never sends it to the client.
- **`steelman-then-attack`** — Restate a lawyer's position in its strongest form, then attack it in a separate phase. For a one-step critique use `$pressure-test-argument`. Never merges the phases or invents authority.
- **`test-understanding`** — Quiz a lawyer on a named concept or matter: short questions, sources demanded, gaps marked. For their argument use `$pressure-test-argument`. Never lectures or invents an authority.
