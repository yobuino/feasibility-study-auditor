# Standard checklist (generated from checks.json - do not edit by hand)

Checklist v1.0.0. Derived from the economic-feasibility-studies SKILL.md (sha256 `5bdacde95c01a02b04ef393d10ffc7e830c24a9b95f098eedc25b8cc38d9ea5e`).

Derived from SKILL.md only. The standard's reference files (methodology.md, financial-model.md, market-research.md, sector-adapters.md, report-template.md, quality-checklist.md, input-schema.yaml, feasibility_model.py) were not available when this checklist was written.

Weights: critical = 3, major = 2, minor = 1. Points: pass 1, partial 0.5, fail 0. Tiers: S = screen, T = standard, F = full.
Business-plan profile: `same` = applies as written, `adapt` = applies with the wording note, `not_required` = excluded for business plans.

## Contents

- A. Framing and screening
- B. Evidence and assumptions
- C. Market and competition
- D. Technical and operational
- E. Legal, regulatory, environmental and social
- F. Financial model
- G. Scenarios and risk
- H. Alternatives
- I. Decision and next steps
- J. Output structure and communication


## A. Framing and screening

### A1 - Decision and decision-maker stated

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* adapt | *Standard reference:* Operating rule 1; Step 1
*Business-plan note:* For a business plan the decision is typically a funding, lending or launch decision.

**Requirement.** The document states which decision it supports (invest, lend, build, pilot, expand...) and who takes that decision.

- **Pass:** Decision AND decision-maker are both explicit.
- **Partial:** Decision is implied by context, or the decision-maker is missing.
- **Fail:** Neither the decision nor the decision-maker can be identified.
- **Fix:** Add a decision brief at the front: the decision, the decision-maker, the decision date.

### A2 - Study parameters declared

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 1

**Requirement.** Six parameters are stated: geography, currency, base date, study horizon, implementation date, project stage.

- **Pass:** All six parameters are stated.
- **Partial:** Four or five of the six are stated.
- **Fail:** Three or fewer are stated.
- **Fix:** Add a parameter block (geography, currency, base date, horizon, implementation date, stage) on page 1 of the study.

### A3 - Decision brief complete

*Severity:* major | *Tiers:* T/F | *Business plan:* adapt | *Standard reference:* Step 1

**Requirement.** The brief covers: problem/opportunity, product or service, customers/beneficiaries, location, capacity, ownership, funding need, target return, constraints, alternatives, decision date (11 items).

- **Pass:** At least 9 of 11 items present, including product/service, customers, location, capacity and funding need.
- **Partial:** 6 to 8 of 11 items present, or 9+ but one of the five mandatory items is missing.
- **Fail:** 5 or fewer items present.
- **Fix:** Write the 11-item decision brief; mark any item that is genuinely unknown as 'not provided'.

### A4 - Scope defined (inside and outside)

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 1

**Requirement.** The study states what is inside and what is outside its scope.

- **Pass:** Explicit in-scope and out-of-scope statements.
- **Partial:** Scope is implied by chapter titles but exclusions are not stated.
- **Fail:** No statement of scope.
- **Fix:** Add an in/out-of-scope paragraph (e.g. land purchase excluded, taxes on dividends excluded).

### A5 - Preliminary screen of fatal constraints

*Severity:* major | *Tiers:* S/T/F | *Business plan:* adapt | *Standard reference:* Step 2
*Business-plan note:* A business plan should at least state the unit-economics and licensing screens.

**Requirement.** The document shows the early check of fatal constraints: prohibited activity, missing site or technology, impossible capacity or timeline, unavailable funding, no credible demand, unresolved licence, unit economics that cannot work.

- **Pass:** At least 6 of the 7 constraints are explicitly checked, each with a result.
- **Partial:** 3 to 5 of the 7 are checked, or a generic 'no blockers identified' statement with partial detail.
- **Fail:** No screening of fatal constraints.
- **Fix:** Add a screening table: 7 constraints x result x evidence. Stop and recommend focused validation if any is fatal.

### A6 - Depth tier declared and honestly matched

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Workflow intro; Output structure; Operating rule 10

**Requirement.** The study declares its depth (screen / standard / full or equivalent) and its content meets the minimum of that tier. It must not imply that a full study replaces licensed technical, legal, tax, environmental or valuation work.

- **Pass:** Depth declared and content meets that tier's minimum (see standard-checklist.md, tier packages).
- **Partial:** Depth not declared but content clearly corresponds to one tier, OR declared depth is slightly overstated.
- **Fail:** Depth materially overstated (e.g. 'due-diligence ready' with no registers), no discernible depth, or claims to replace licensed professional work.
- **Fix:** State the depth tier on the cover page and either complete the missing tier components or downgrade the claim.


## B. Evidence and assumptions

### B1 - Assumptions ledger exists

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 3

**Requirement.** A consolidated assumptions ledger/register exists, listing each material assumption with its value, unit, classification label and source or rationale. (For screen-tier documents a compact register of the key drivers is enough.)

- **Pass:** Consolidated ledger covering at least 80% of material assumptions, each with value, label and source/rationale.
- **Partial:** Assumptions are listed but scattered, without labels, or covering less than 80% of material values.
- **Fail:** No ledger or list of assumptions.
- **Fix:** Build the ledger before writing conclusions: one row per material value with value, unit, label, source/rationale.

### B2 - Six-label classification applied

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 3

**Requirement.** Every material hardcoded value is labelled user_input, primary_source, secondary_source, benchmark, assumption or calculated (or a documented equivalent mapping). For screen-tier documents labelling the 15 or so key drivers is enough.

- **Pass:** At least 90% of material values carry one of the six labels (or a mapped equivalent defined in the document).
- **Partial:** 50% to 89% of material values are labelled.
- **Fail:** Fewer than 50% labelled, or no labelling scheme.
- **Fix:** Add a label column to the ledger and label every material value; re-label anything unsupported as 'assumption'.

### B3 - Labels are truthful (spot-check)

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 3; Communication and safety

**Requirement.** A sample of material numbers (at least 10; at least 5 for screen tier) is traced: each label must match the evidence (a primary_source number has a primary source, a calculated number can be re-derived, an assumption is not presented as fact). Status must agree with the number_spot_check table (computed by the scoring script).

- **Pass:** At least 90% of sampled numbers are 'supported' and no decision-critical number is mislabelled or unsupported.
- **Partial:** 70% to 89% of sampled numbers are 'supported' and no decision-critical number is unsupported.
- **Fail:** Below 70% supported, or any decision-critical number is mislabelled/unsupported.
- **Fix:** Re-trace every flagged number to its source or relabel it as an assumption with rationale.

### B4 - Source records complete

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 4

**Requirement.** Each source records URL, publisher, publication/as-of date, access date, unit, geography and reliability (full tier: for all sources; standard tier: for all decision-critical sources).

- **Pass:** At least 90% of the relevant sources have all seven fields.
- **Partial:** Sources list publisher + date (+ URL) but most lack access date, unit, geography or reliability.
- **Fail:** Sources are absent, or only named without publisher/date/URL.
- **Fix:** Create a source register with the seven fields; add reliability ratings.

### B5 - Source quality and currency flagged

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 4; Communication and safety

**Requirement.** Decision-critical evidence is current, local and primary where available; stale, undated, methodologically opaque or geographically mismatched sources are flagged rather than silently used.

- **Pass:** Key sources are current (generally within 24 months for prices/market data unless justified), local, primary where available, and weaknesses are flagged.
- **Partial:** Sources are acceptable but weaknesses are not flagged, or a few key figures use older/non-local sources without comment.
- **Fail:** Decision-critical figures rest on stale, undated, foreign or opaque sources with no flag, or no sources at all.
- **Fix:** Replace or flag weak sources; state why a non-local or older source is used and its effect on confidence.

### B6 - Decision-critical estimates cross-checked

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 4; Step 3

**Requirement.** Each decision-critical estimate (price, volume, capex, opex, demand) is supported by at least two independent sources or a triangulation, or is explicitly flagged as single-source with lower confidence.

- **Pass:** All decision-critical estimates are cross-checked or explicitly flagged as single-source.
- **Partial:** Some (but not all) decision-critical estimates are cross-checked.
- **Fail:** No cross-checking and no single-source flagging.
- **Fix:** Cross-check price, volume, capex and opex against a second source; otherwise flag as low-confidence.

### B7 - Evidence cut-off date stated

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Communication and safety

**Requirement.** The document states the date up to which evidence was collected.

- **Pass:** Explicit evidence cut-off / data-as-of date.
- **Partial:** Only the document date is given, with no statement about evidence.
- **Fail:** No date information at all.
- **Fix:** Add 'Evidence cut-off: <date>' to the cover and the executive summary.

### B8 - Input-gap register and status vocabulary

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 2; Communication and safety

**Requirement.** Missing inputs are listed in an input-gap register, with provisional assumptions labelled; the document distinguishes 'not provided', 'not found', 'not applicable' and 'assumed'.

- **Pass:** A gap register exists AND the four-way vocabulary (or documented equivalent) is used consistently.
- **Partial:** Gaps are mentioned loosely, or the vocabulary is used inconsistently.
- **Fail:** No gap register; unknown inputs are silently filled with numbers.
- **Fix:** Add an input-gap register (item, impact on decision, status, who provides, due date).

### B9 - Evidence plan / source map across categories

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 3

**Requirement.** The evidence plan covers: market, customers, competitors, prices, suppliers, labour, utilities, land/rent, permits, tax, financing, technology, logistics, environment, macro variables (15 categories).

- **Pass:** At least 12 of 15 categories covered or explicitly marked not applicable with a reason.
- **Partial:** 7 to 11 of 15 categories covered.
- **Fail:** 6 or fewer categories covered.
- **Fix:** Add a source map table with one row per category and the evidence status.

### B10 - No fabricated or unsupported hard claims

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Communication and safety

**Requirement.** Market share, supplier quotes, permits, tax rates, investor commitments and forecasts are never invented: each has a verifiable source or is explicitly labelled as an assumption.

- **Pass:** Every such claim is sourced or labelled as an assumption.
- **Partial:** One or two non-decision-critical claims lack a source or label.
- **Fail:** Any decision-critical claim is unsupported, or three or more claims are unsupported.
- **Fix:** Remove or relabel every unsupported claim; obtain written quotes/commitments before citing them.


## C. Market and competition

### C1 - Market boundaries explicit

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** Market size is defined with explicit boundaries (geography, segment, unit, period). TAM/SAM/SOM are used only when each is defined.

- **Pass:** Boundaries stated; any TAM/SAM/SOM terms are each defined.
- **Partial:** Market size given without clear boundaries, or TAM/SAM/SOM used with partial definitions.
- **Fail:** Market size asserted without definition, or TAM/SAM/SOM used loosely or circularly.
- **Fix:** Define the market (who, where, what unit, which period) before sizing it.

### C2 - Top-down and bottom-up triangulation

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** Top-down market data is triangulated with bottom-up drivers (customers x frequency x price; capacity x utilisation x tariff; transactions x take rate), and the gap is reconciled.

- **Pass:** Both methods are shown and the difference is reconciled or explained.
- **Partial:** Only one method, or both shown without reconciliation.
- **Fail:** A headline market number only.
- **Fix:** Add a bottom-up build from the project's own drivers and reconcile it with the top-down figure.

### C3 - Customer segmentation and willingness to pay

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** Customer segments are defined and willingness to pay is tested with stated evidence (survey, quotes, comparable prices, pilot) and a method/sample.

- **Pass:** Segments defined AND willingness to pay evidenced with method/sample.
- **Partial:** Segments defined but willingness to pay asserted.
- **Fail:** No segmentation and no pricing evidence.
- **Fix:** Run or cite price-sensitivity evidence (survey, price benchmarks, pilot) per segment.

### C4 - Competitors and substitutes mapped

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** Direct competitors, indirect competitors and substitutes are mapped with capacity/price/position where available.

- **Pass:** Named competitors (direct and indirect) with relevant attributes, plus substitutes.
- **Partial:** Direct competitors only, or unnamed/generic competition description.
- **Fail:** No competitor analysis.
- **Fix:** Add a competitor table: name, offer, price, capacity, position, evidence link; add substitutes.

### C5 - Market share plausibility tested

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** The proposed market share or volume is tested against competitor capacity and local constraints, and the result is shown.

- **Pass:** An explicit test of share/volume against competitor capacity or demand ceiling, with the result.
- **Partial:** Share stated with qualitative support only.
- **Fail:** Share asserted without test, or share exceeds the capacity-limited ceiling.
- **Fix:** Show the arithmetic: demand ceiling, competitors' capacity, resulting attainable share.

### C6 - Seasonality and geographic differences

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 4

**Requirement.** Seasonality and geographic differences are addressed in the demand/revenue profile, or justified as not relevant.

- **Pass:** Addressed in the revenue profile, or explicitly justified as not relevant.
- **Partial:** Mentioned in text but not reflected in the revenue profile.
- **Fail:** Not addressed.
- **Fix:** Add a monthly seasonality index to the revenue build or justify its absence.


## D. Technical and operational

### D1 - Operating description complete

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 5

**Requirement.** Covers site, process, capacity, technology maturity, equipment, utilities, raw materials and suppliers (8 items).

- **Pass:** At least 7 of 8 items covered.
- **Partial:** 4 to 6 of 8 items covered.
- **Fail:** 3 or fewer items covered.
- **Fix:** Complete the technical chapter; list unknown items in the gap register.

### D2 - Bottleneck resource and capacity-to-output conversion

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 5

**Requirement.** The bottleneck resource is identified and the conversion of capacity into saleable output (yield, uptime, utilisation, losses) is shown.

- **Pass:** Bottleneck named AND conversion from nameplate capacity to saleable output shown numerically.
- **Partial:** Capacity stated, conversion discussed qualitatively.
- **Fail:** Capacity equals sales with no conversion, or no capacity analysis.
- **Fix:** Show nameplate capacity -> effective capacity -> saleable output, and the limiting resource.

### D3 - Implementation schedule, ramp-up and dependencies

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 5

**Requirement.** An implementation schedule, ramp-up path and key dependencies (critical path) are given.

- **Pass:** Schedule with milestones, ramp-up path and named dependencies.
- **Partial:** Schedule or ramp-up given, not both, or dependencies missing.
- **Fail:** Neither schedule nor ramp-up.
- **Fix:** Add a dated schedule, a ramp-up curve and a dependency list.

### D4 - Quality, maintenance, logistics, staffing, governance

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 5

**Requirement.** Quality, maintenance, logistics, staffing and governance arrangements are described (5 items).

- **Pass:** At least 4 of 5 items covered.
- **Partial:** 2 to 3 of 5 items covered.
- **Fail:** 0 to 1 items covered.
- **Fix:** Add operating-model paragraphs for the missing items.

### D5 - Digital project specifics

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 5
*Conditional:* Only if the project has a material digital component; otherwise mark not_applicable (reason: not_digital).

**Requirement.** If the project has a digital component: architecture, development effort, hosting, security, support, data and scalability are covered.

- **Pass:** At least 6 of 7 digital topics covered.
- **Partial:** 3 to 5 of 7 topics covered.
- **Fail:** 2 or fewer topics covered.
- **Fix:** Add architecture, effort estimate, hosting/security/support costs and scalability limits.


## E. Legal, regulatory, environmental and social

### E1 - Regulatory inventory with status

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 6

**Requirement.** Licences, permits, zoning, standards, labour rules, tax registrations, data/privacy duties, IP and procurement constraints (9 items) are listed with authority and status (obtained / pending / not started).

- **Pass:** At least 7 of 9 items covered (or marked not applicable with a reason), with status.
- **Partial:** 4 to 6 of 9 items covered, or covered without status.
- **Fail:** 3 or fewer items covered.
- **Fix:** Build a permit/licence register: item, authority, status, lead time, cost, owner.

### E2 - Environmental, safety and social feasibility

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 6

**Requirement.** Covers environmental approvals, waste/emissions, health and safety, community effects, inclusion and climate exposure (6 items).

- **Pass:** At least 5 of 6 items covered.
- **Partial:** 3 to 4 of 6 items covered.
- **Fail:** 2 or fewer items covered.
- **Fix:** Add an environmental and social section; if an item is not relevant say why.

### E3 - No unsupported compliance claims

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Step 6; Communication and safety
*Absence-type check:* `pass` may rest on a documented full-text search (`searched_for`) instead of quotes.

**Requirement.** The document does not claim compliance or permit status without a source or professional confirmation; unknowns are marked pending or assumed.

- **Pass:** Every compliance/permit statement is sourced, confirmed or marked pending/assumed.
- **Partial:** One or two non-critical statements lack support.
- **Fail:** Blanket or decision-critical compliance claims with no support (e.g. 'all permits secured').
- **Fix:** Rewrite each claim with its source or change to 'pending / to be confirmed by qualified local review'.

### E4 - Obligations converted into cost, timeline or risk

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 6

**Requirement.** Legal, regulatory and environmental obligations are converted into cost lines, schedule items, dependencies or risk-register entries.

- **Pass:** At least 80% of identified obligations are traceable to a cost, timeline, dependency or risk entry.
- **Partial:** 40% to 79% traceable.
- **Fail:** Fewer than 40% traceable.
- **Fix:** Map each obligation to a model line, schedule milestone or risk entry.


## F. Financial model

### F1 - Nominal vs real basis and inflation

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 5

**Requirement.** The document states whether cash flows are nominal or real, whether the discount rate is nominal or real (consistent with the cash flows), and the inflation assumption(s).

- **Pass:** Basis of cash flows AND discount rate stated, consistent, with inflation assumption(s) stated.
- **Partial:** Basis stated for only one, or inflation not stated.
- **Fail:** Basis unstated or nominal and real are mixed.
- **Fix:** State nominal/real for flows and rate; align them; state inflation by cost/revenue line if different.

### F2 - Explicit tax, VAT, FX, financing, depreciation, working-capital treatment

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 5

**Requirement.** Six treatments are explicit: income tax, VAT/sales tax, exchange rate, financing, depreciation, working capital.

- **Pass:** All six stated (or not applicable with a reason).
- **Partial:** 3 to 5 of 6 stated.
- **Fail:** 2 or fewer stated.
- **Fix:** Add a 'financial conventions' section covering the six treatments.

### F3 - Time granularity (monthly build/ramp, annual after)

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** A monthly model is used for build and ramp-up with annual summaries for the remainder of the horizon (quarterly acceptable only for short ramp-ups and when stated).

- **Pass:** Monthly build/ramp-up and annual summary thereafter (full tier: monthly is mandatory).
- **Partial:** Quarterly granularity, or annual-only where the build/ramp-up is 12 months or less and this is stated.
- **Fail:** Annual-only with build/ramp longer than 12 months, or no period structure.
- **Fix:** Rebuild the first 12-36 months monthly; keep annual summaries for later years.

### F4 - Sources and uses, startup costs, contingency, funding gap

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** A balanced sources-and-uses table, itemised startup costs, a contingency with its basis, and the funding gap are present.

- **Pass:** All four elements present and sources equal uses.
- **Partial:** Two or three elements present.
- **Fail:** One or no elements, or sources do not equal uses.
- **Fix:** Build sources and uses (they must balance), itemise capex and pre-opening costs, state contingency % and basis, state the funding gap.

### F5 - Revenue build: drivers, ramp-up, seasonality, collection timing

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Revenue is built from drivers (volume x price), with ramp-up, seasonality and collection timing.

- **Pass:** All four elements present (seasonality may be n/a with reason).
- **Partial:** Two or three elements present.
- **Fail:** One or none (e.g. revenue entered as a lump growth %).
- **Fix:** Rebuild revenue from volume x price drivers with a ramp and collection terms.

### F6 - Cost build: variable/fixed, staffing, maintenance, marketing, insurance

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Costs are split into variable and fixed and cover staffing, maintenance, marketing and insurance.

- **Pass:** At least 4 of 5 elements explicit, including the variable/fixed split.
- **Partial:** 2 to 3 of 5 elements.
- **Fail:** 1 or none.
- **Fix:** Split costs into variable/fixed and add the missing lines.

### F7 - Taxes, working capital, replacement capex, closure/terminal costs modelled

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Taxes, working capital, replacement capex and closure/terminal costs are modelled.

- **Pass:** All four modelled (or not applicable with a reason).
- **Partial:** 2 to 3 of 4 modelled.
- **Fail:** 1 or none.
- **Fix:** Add the missing lines to the cash flow.

### F8 - Statements and schedules

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Income statement, cash-flow statement and (if there is debt) a debt schedule are presented.

- **Pass:** All applicable statements/schedules presented by period.
- **Partial:** Cash flow only, or income statement + cash flow with debt present but no debt schedule.
- **Fail:** No period-by-period cash-flow projection.
- **Fix:** Add the missing statements; tie them together (see F12).

### F9 - Metric set reported

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7

**Requirement.** Reports NPV, IRR, payback, margins, break-even volume/value, runway/minimum cash and DSCR (if debt); MIRR where a single rate is needed or IRR is unreliable.

- **Pass:** At least 6 of the 7 metrics reported (DSCR n/a without debt).
- **Partial:** 3 to 5 of 7 reported.
- **Fail:** 2 or fewer, or IRR alone.
- **Fix:** Add the missing metrics from the cash-flow series.

### F10 - Discount rate documented and period-consistent

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7

**Requirement.** The discount rate value, its basis (effective per period / effective annual / nominal annual), its derivation (WACC/hurdle) and its conversion to the cash-flow period are documented, with the annual equivalent reported.

- **Pass:** All four elements documented and consistent with cash-flow frequency (recalc shows no rate-basis mismatch).
- **Partial:** Rate and derivation documented, conversion/basis not shown, no mismatch detected.
- **Fail:** Rate undocumented, or recalculation shows an annual rate applied to sub-annual flows (or other basis mismatch).
- **Fix:** Document rate, basis, derivation and conversion (e.g. (1+r)^(1/12)-1 for monthly flows); report the annual equivalent.

### F11 - IRR and break-even handled correctly

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Where IRR is null or non-unique (multiple sign changes) it is explained and NPV/MIRR/thresholds are used instead. Break-even is stated with contribution per unit, or the reason it cannot exist (zero/negative contribution) is stated.

- **Pass:** IRR caveats stated where cash flows have more than one sign change; break-even consistent with unit contribution.
- **Partial:** Minor omissions (e.g. caveat missing but IRR is unique; break-even without contribution shown).
- **Fail:** A single IRR is reported for cash flows with multiple sign changes with no caveat, or a break-even is reported where contribution is <= 0.
- **Fix:** Use the recalc script's IRR roots; add caveats; report break-even with contribution per unit.

### F12 - Model reconciliation

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 8
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Sources equal uses; opening cash + net flow = closing cash in every period; working-capital movements, debt interest/principal and taxes tie across statements; a balance sheet (if presented) balances.

- **Pass:** All testable tie-outs pass (recalc script or direct inspection) and no contradiction is found.
- **Partial:** Some tie-outs could be tested and pass, the rest cannot be tested from the material provided (and this is stated).
- **Fail:** Any contradiction is found, or a document that presents statements gives no tie-out possibility at all.
- **Fix:** Fix the break; add a reconciliation checks sheet that is zero when the model is correct.

### F13 - Independent recalculation of headline metrics

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 8; Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** NPV, IRR/MIRR, payback and break-even are recomputed from the cash flows in the document (scripts/financial_recalc.py) and match the reported values within tolerance (NPV +/-1% relative, IRR +/-0.1 percentage point, payback +/-0.1 period).

- **Pass:** All recomputable headline metrics are within tolerance.
- **Partial:** Some metrics recomputed and within tolerance; others cannot be recomputed from the material shown (stated).
- **Fail:** Any metric outside tolerance, or the document claims NPV/IRR but gives no cash flows by period to verify them.
- **Fix:** Publish the period-by-period cash flows; correct the metrics or the cash flows.

### F14 - Financial vs economic/social lens separated

*Severity:* minor | *Tiers:* T/F | *Business plan:* adapt | *Standard reference:* Operating rule 6
*Conditional:* Only if the document claims economic/social benefits or is a public-interest project; otherwise mark not_applicable (reason: no_social_claims).

**Requirement.** If the document claims economic or social benefits (jobs, externalities, shadow prices, distributional effects) these are kept separate from financial cash flows, with adjustments (taxes, transfers, shadow prices) stated.

- **Pass:** Economic/social analysis is separate from the financial analysis, with adjustments shown.
- **Partial:** Benefits are quantified but mixed into financial cash flows or adjustments not shown.
- **Fail:** Economic/social benefits are asserted and counted in project returns without separation.
- **Fix:** Create a separate economic analysis with explicit adjustments.

### F15 - Model warnings and limitations surfaced

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7
*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.

**Requirement.** Warnings and limitations produced by the model (non-unique IRR, negative cash months, covenant/DSCR breaches, rate conversions) are surfaced in the deliverable and addressed.

- **Pass:** Warnings/limitations are listed and each is addressed (e.g. negative cash months funded).
- **Partial:** Some are surfaced; others visible in the numbers but not flagged.
- **Fail:** Visible issues (negative cash, DSCR < 1, multiple IRR roots) are not flagged anywhere.
- **Fix:** Add a 'model checks and warnings' section.

### F16 - Terminal value and horizon treatment

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 7; Operating rule 5

**Requirement.** The treatment of terminal/residual value (none, exit multiple, perpetuity, closure costs) is explicit and justified, and the share of NPV that comes from the terminal value is disclosed.

- **Pass:** Approach explicit, justified, and terminal share of NPV disclosed.
- **Partial:** Approach explicit but not justified, or share not disclosed.
- **Fail:** Unstated, or NPV is positive only because of an undisclosed terminal value.
- **Fix:** State the approach and show NPV with and without terminal value.


## G. Scenarios and risk

### G1 - Conservative, base and upside cases quantified

*Severity:* critical | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Operating rule 7; Step 8

**Requirement.** Three cases are produced (conservative, base, upside) with quantified outputs for each (NPV, IRR/MIRR, payback, minimum cash).

- **Pass:** Three cases each with quantified outputs.
- **Partial:** Two cases, or three cases with outputs for only some.
- **Fail:** A single forecast.
- **Fix:** Build the three cases from written narratives and report the same KPIs for each.

### G2 - Scenario narratives and consistent assumption changes

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 8

**Requirement.** Each scenario has a written narrative, and linked assumptions move together consistently (e.g. lower volume with higher unit cost).

- **Pass:** Narratives defined for each case and linked drivers move coherently.
- **Partial:** Narratives given but drivers changed inconsistently or only partly.
- **Fail:** No narratives; scenarios are arbitrary +/- percentages.
- **Fix:** Write a narrative per case first, then derive the driver changes from it.

### G3 - Sensitivity variable coverage

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 8

**Requirement.** Sensitivities cover (where relevant): price, volume/utilisation, variable cost, fixed cost, capex, launch delay, working capital, exchange rate, inflation, tax, interest rate, exit/terminal value (12 variables).

- **Pass:** At least 10 of the applicable 12 variables tested.
- **Partial:** 6 to 9 variables tested.
- **Fail:** 5 or fewer variables tested, or no sensitivity analysis.
- **Fix:** Add the missing variables to the sensitivity table.

### G4 - One-way sensitivities and break-even thresholds

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 8; Step 10

**Requirement.** One-way sensitivity results are shown (table or tornado). At full tier, break-even thresholds (the value at which NPV = 0) are stated for key drivers.

- **Pass:** One-way results shown; at full tier thresholds also stated.
- **Partial:** Results shown but thresholds missing at full tier, or only some drivers shown.
- **Fail:** No one-way sensitivity results.
- **Fix:** Add a one-way table and the NPV = 0 threshold for price, volume and cost.

### G5 - Risk register fields complete

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 8

**Requirement.** The risk register records for each material risk: probability, impact, early warning, owner, mitigation, residual risk and trigger (7 fields).

- **Pass:** At least 90% of listed risks carry all seven fields.
- **Partial:** A register exists with at least four of the seven fields.
- **Fail:** No register, or a bare list of risks without probability/impact.
- **Fix:** Rebuild the register with the seven fields.


## H. Alternatives

### H1 - Alternatives compared on a common basis

*Severity:* major | *Tiers:* F | *Business plan:* not_required | *Standard reference:* Step 9

**Requirement.** Alternatives (locations, sizes, technologies, business models, financing structures and the do-nothing option) are compared on the same horizon, cash-flow definition and discount rate, with quantitative and qualitative criteria and explained trade-offs (not just highest IRR).

- **Pass:** At least two alternatives plus do-nothing, same basis, both criteria types, trade-offs explained.
- **Partial:** Alternatives listed but not compared quantitatively, or compared on inconsistent bases.
- **Fail:** No alternatives, or ranking by IRR alone.
- **Fix:** Add a comparison table on a common basis and discuss trade-offs.


## I. Decision and next steps

### I1 - Recommendation uses a permitted label

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* adapt | *Standard reference:* Operating rule 9; Step 10
*Business-plan note:* A business plan should still state the go/no-go posture and conditions for the funding or launch decision.

**Requirement.** The recommendation is one of: proceed, proceed subject to conditions, revise and re-test, pilot, do not proceed.

- **Pass:** One of the five labels is stated explicitly.
- **Partial:** A clear recommendation in other words that maps unambiguously to one of the five.
- **Fail:** No recommendation, 'feasible/not feasible' without conditions, or contradictory recommendations.
- **Fix:** State one of the five labels and the conditions attached.

### I2 - Thresholds and conditions that would change the decision

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 9; Step 10

**Requirement.** Quantified thresholds and conditions that would change the decision are stated (e.g. minimum price, minimum utilisation, maximum capex, financing terms).

- **Pass:** At least three quantified thresholds plus conditions.
- **Partial:** Conditions given qualitatively, or fewer than three thresholds.
- **Fail:** None.
- **Fix:** Add the decision thresholds table (driver, base value, NPV = 0 value, action).

### I3 - Recommendation consistent with the evidence and the model

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 9; Step 10

**Requirement.** The recommendation follows from the model results and evidence (e.g. not 'proceed' when the base-case NPV is negative without explanation).

- **Pass:** Recommendation follows from the shown outputs and evidence.
- **Partial:** A minor inconsistency that is explained in the text.
- **Fail:** The recommendation contradicts the model results or evidence.
- **Fix:** Align the recommendation with the numbers or explain precisely why not.

### I4 - Conditions precedent, validation, approvals, funding milestones

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 10

**Requirement.** Conditions precedent, validation experiments, required approvals and funding milestones are listed.

- **Pass:** All four listed.
- **Partial:** Two or three listed.
- **Fail:** One or none.
- **Fix:** Add the four lists with owners and dates.

### I5 - 30/60/90-day action plan

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 10

**Requirement.** A 30/60/90-day plan with owners and actions is given.

- **Pass:** Actions in all three horizons, with owners.
- **Partial:** Generic next steps, or only one or two horizons.
- **Fail:** None.
- **Fix:** Add a 30/60/90-day plan with owners.

### I6 - Re-run triggers specified

*Severity:* minor | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Step 10

**Requirement.** The document states what must be re-run when new evidence arrives.

- **Pass:** Explicit triggers mapped to the parts of the analysis to re-run.
- **Partial:** Generic 'update when new information is available'.
- **Fail:** None.
- **Fix:** Add a table: evidence event -> part of the model to re-run.


## J. Output structure and communication

### J1 - Decision-oriented executive summary with KPI table

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Required output structure

**Requirement.** The executive summary is decision-oriented and includes a compact KPI table.

- **Pass:** Summary states the recommendation and contains a KPI table (e.g. NPV, IRR, payback, funding need, minimum cash, key margin).
- **Partial:** Summary without KPI table, or KPI table without a decision statement.
- **Fail:** No executive summary.
- **Fix:** Rewrite the summary around the decision and add the KPI table.

### J2 - Appendix coverage

*Severity:* major | *Tiers:* T/F | *Business plan:* same | *Standard reference:* Required output structure

**Requirement.** Detailed assumptions, monthly model outputs, sources, calculations, risks and sensitivity tables are in appendices (6 items).

- **Pass:** At least 5 of 6 present.
- **Partial:** 3 to 4 of 6 present.
- **Fail:** 2 or fewer present.
- **Fix:** Move detail into appendices and add the missing ones.

### J3 - Full-tier package complete

*Severity:* critical | *Tiers:* F | *Business plan:* same | *Standard reference:* Required output structure (full)

**Requirement.** Full tier requires: source and assumption registers, monthly ramp-up, reconciled statements/schedules, alternative comparison, sensitivity thresholds, professional-review dependencies (6 items).

- **Pass:** All six present.
- **Partial:** Four or five present.
- **Fail:** Three or fewer present.
- **Fix:** Complete the missing components or downgrade the claimed tier.

### J4 - Screen-tier package complete

*Severity:* major | *Tiers:* S | *Business plan:* same | *Standard reference:* Required output structure (screen)

**Requirement.** Screen tier requires: decision card, fatal constraints, provisional unit economics, evidence gaps, cheapest next tests (5 items).

- **Pass:** All five present.
- **Partial:** Three or four present.
- **Fail:** Two or fewer present.
- **Fix:** Add the missing items; cheapest next tests should be ranked by cost and information value.

### J5 - Decision-support disclaimer present

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Communication and safety

**Requirement.** Contains the sentence 'This analysis is decision support, not investment, legal, tax, engineering, or regulatory advice.' or an equivalent that names all five advice types.

- **Pass:** The exact sentence, or an equivalent naming investment, legal, tax, engineering and regulatory advice.
- **Partial:** A generic disclaimer that does not name all five.
- **Fail:** No disclaimer.
- **Fix:** Insert the sentence verbatim in the executive summary and the limitations section.

### J6 - Limitations and professional-review note

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Operating rule 10

**Requirement.** A limitations note states that regulated activities, major construction, environmental impact, tax, legal, engineering and financing terms need qualified local review.

- **Pass:** Note present and names the relevant professional-review areas for this project.
- **Partial:** Generic limitations without naming the areas.
- **Fail:** No limitations or review note.
- **Fix:** Add a limitations section naming the professional reviews required.

### J7 - Plain language and consistent language

*Severity:* minor | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Communication and safety

**Requirement.** Financial terms are explained plainly and the document is written consistently in the language of its audience.

- **Pass:** Terms explained (glossary or inline) and language consistent.
- **Partial:** Terms mostly unexplained, or mixed languages in the same section.
- **Fail:** Jargon-only text that the decision-maker cannot follow.
- **Fix:** Add a short glossary and unify the language.

### J8 - No guarantee-of-profit language

*Severity:* critical | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Purpose; Communication and safety
*Absence-type check:* `pass` may rest on a documented full-text search (`searched_for`) instead of quotes.

**Requirement.** The document never promises profit, return or certainty, and acknowledges uncertainty.

- **Pass:** No guarantee/certainty language; uncertainty acknowledged.
- **Partial:** Isolated over-confident phrasing outside the recommendation and executive summary.
- **Fail:** Guarantee or certainty language in the executive summary, recommendation or investor-facing text.
- **Fix:** Replace guarantees with ranges, probabilities and conditions.

### J9 - No exposed credentials or private data

*Severity:* major | *Tiers:* S/T/F | *Business plan:* same | *Standard reference:* Communication and safety
*Absence-type check:* `pass` may rest on a documented full-text search (`searched_for`) instead of quotes.

**Requirement.** No credentials, personal identifiers, bank details or confidential source material are exposed in the document.

- **Pass:** None found.
- **Partial:** Not used for this check (pass or fail only).
- **Fail:** Any credential, personal identifier or bank detail is exposed.
- **Fix:** Remove and rotate any exposed credential; redact personal data.


## Red flags

| ID | Severity | Red flag | Linked checks |
|---|---|---|---|
| RF-01 | major | Profit guarantee or certainty language | J8, I3 |
| RF-02 | major | Single-scenario forecast presented as the expected outcome | G1 |
| RF-03 | blocker | Reconciliation break (sources != uses, cash roll-forward or balance sheet does not tie) | F4, F12 |
| RF-04 | blocker | Reported NPV/IRR/MIRR/payback outside tolerance of independent recalculation | F13 |
| RF-05 | blocker | Discount rate basis does not match cash-flow period | F10 |
| RF-06 | blocker | Unsourced market share, supplier quote, permit, tax rate, investor commitment or forecast presented as fact | B3, B10 |
| RF-07 | major | Nominal and real values mixed | F1 |
| RF-08 | major | Unsupported compliance or permit claim | E3 |
| RF-09 | major | Undisclosed terminal value drives the result | F16 |
| RF-10 | blocker | Recommendation contradicts the model results | I3 |
| RF-11 | major | Assumed share/volume exceeds competitor capacity or demand ceiling | C5 |
| RF-12 | blocker | Credentials or private data exposed | J9 |
| RF-13 | major | Stale, undated or geographically mismatched source drives a decision-critical figure without a flag | B5 |
| RF-14 | blocker | Cited source cannot be confirmed (mismatch or not found) for a decision-critical figure | B4, B6 |
| RF-15 | major | Depth overclaimed or study presented as replacing licensed professional work | A6, J6 |
