# Feasibility Standard Conformance Audit

| | |
|---|---|
| **Document audited** | weak-study.md (Sunrise Bottled Water Plant) |
| **Document type** | feasibility study |
| **Depth tier assessed** | standard |
| **Depth tier claimed by the document** | none |
| **Audit date** | 2026-12-03 |
| **Standard** | economic-feasibility-studies (SKILL.md sha256 5bdacde95c01...), checklist v1.0.0 |

## Verdict

### Does not conform

- **Conformance score:** 8.0 / 100
- **Assessable coverage:** 100.0% of the weighted checks could be assessed
- Checks: 2 pass, 6 partial, 55 fail, 2 not applicable, 0 not assessable (of 65 required for this tier)
- **Why this verdict:** confirmed blocker red flag(s): RF-03, RF-04, RF-06
- Critical checks failed: B1 (Assumptions ledger exists), B2 (Six-label classification applied), B3 (Labels are truthful (spot-check)), B10 (No fabricated or unsupported hard claims), E3 (No unsupported compliance claims), F1 (Nominal vs real basis and inflation), F4 (Sources and uses, startup costs, contingency, funding gap), F10 (Discount rate documented and period-consistent), F12 (Model reconciliation), F13 (Independent recalculation of headline metrics), G1 (Conservative, base and upside cases quantified), I2 (Thresholds and conditions that would change the decision), I3 (Recommendation consistent with the evidence and the model), J8 (No guarantee-of-profit language)
- Confirmed red flags: RF-01 (Profit guarantee or certainty language), RF-02 (Single-scenario forecast presented as the expected outcome), RF-03 (Reconciliation break (sources != uses, cash roll-forward or balance sheet does not tie)), RF-04 (Reported NPV/IRR/MIRR/payback outside tolerance of independent recalculation), RF-06 (Unsourced market share, supplier quote, permit, tax rate, investor commitment or forecast presented as fact), RF-08 (Unsupported compliance or permit claim)

## Priority gaps to fix first

| # | Check | Status | Gap / note | Fix |
|---|---|---|---|---|
| 1 | **B1** Assumptions ledger exists (critical) | FAIL | No assumptions ledger or list of assumptions. | Build the ledger before writing conclusions: one row per material value with value, unit, label, source/rationale. |
| 2 | **B10** No fabricated or unsupported hard claims (critical) | FAIL | Decision-critical claims (market worth, 40% share, permits obtained) have no source and are not labelled as assumptions. | Remove or relabel every unsupported claim; obtain written quotes/commitments before citing them. |
| 3 | **B2** Six-label classification applied (critical) | FAIL | No classification labels anywhere. | Add a label column to the ledger and label every material value; re-label anything unsupported as 'assumption'. |
| 4 | **B3** Labels are truthful (spot-check) (critical) | FAIL | 0% of sampled numbers are traceable; every decision-critical number is unsupported (see spot-check table). | Re-trace every flagged number to its source or relabel it as an assumption with rationale. |
| 5 | **E3** No unsupported compliance claims (critical) | FAIL | Blanket compliance claims with no source or confirmation. | Rewrite each claim with its source or change to 'pending / to be confirmed by qualified local review'. |
| 6 | **F1** Nominal vs real basis and inflation (critical) | FAIL | Nominal/real basis and inflation never stated. | State nominal/real for flows and rate; align them; state inflation by cost/revenue line if different. |
| 7 | **F10** Discount rate documented and period-consistent (critical) | FAIL | Rate stated (12%) but no basis, derivation or period conversion; reported NPV does not reproduce from it. | Document rate, basis, derivation and conversion (e.g. (1+r)^(1/12)-1 for monthly flows); report the annual equivalent. |
| 8 | **F12** Model reconciliation (critical) | FAIL | Reconciliation fails: sources of funds (90M) differ from uses (105M); the initial outflow (100M) matches neither. | Fix the break; add a reconciliation checks sheet that is zero when the model is correct. |

## Scorecard by area

| Area | Checks | Pass | Partial | Fail | Score |
|---|---|---|---|---|---|
| A. Framing and screening | 6 | 0 | 1 | 5 | 12.5 |
| B. Evidence and assumptions | 10 | 0 | 0 | 10 | 0.0 |
| C. Market and competition | 6 | 0 | 0 | 6 | 0.0 |
| D. Technical and operational | 5 | 0 | 0 | 4 | 0.0 |
| E. Legal, regulatory, environmental and social | 4 | 0 | 0 | 4 | 0.0 |
| F. Financial model | 16 | 0 | 3 | 12 | 9.7 |
| G. Scenarios and risk | 5 | 0 | 0 | 5 | 0.0 |
| I. Decision and next steps | 6 | 0 | 1 | 5 | 10.7 |
| J. Output structure and communication | 7 | 2 | 1 | 4 | 32.1 |

Excluded: H1 (tier), J3 (tier), J4 (tier)

## Red flags

| ID | Red flag | Severity | Confirmed | Evidence / explanation |
|---|---|---|---|---|
| RF-01 | Profit guarantee or certainty language | major | YES | "it is risk-free and will definitely return 35% per year" (L6). Certainty and guarantee language in the executive summary. |
| RF-02 | Single-scenario forecast presented as the expected outcome | major | YES | "will definitely return 35% per year" (L6). A single forecast is presented as the expected outcome with no scenarios. |
| RF-03 | Reconciliation break (sources != uses, cash roll-forward or balance sheet does not tie) | blocker | YES | Sources of funds total 90M DZD but uses total 105M DZD. |
| RF-04 | Reported NPV/IRR/MIRR/payback outside tolerance of independent recalculation | blocker | YES | NPV, IRR and payback all fall outside tolerance of the independent recalculation. |
| RF-06 | Unsourced market share, supplier quote, permit, tax rate, investor commitment or forecast presented as fact | blocker | YES | "our market share will reach 40% in year 2" (L16). Market share and market value are presented as facts with no source or assumption label. |
| RF-08 | Unsupported compliance or permit claim | major | YES | "All permits have been obtained and the plant is fully compliant with all regulations." (L6). Blanket permit and compliance claim with no source or confirmation. |

## Independent financial recalculation

Period: annual; first flow at t0: True; discount rate per period: 0.120000; annual equivalent: 0.120000

| Metric | Claimed | Recomputed | Within tolerance |
|---|---|---|---|
| npv | 48500000.0000 | 40773420.7078 | **NO** |
| irr (effective_annual) | 0.2800 | 0.2498 | **NO** |
| payback_years | 2.5000 | 3.0000 | **NO** |

- Recomputed npv: 40773420.7078
- Recomputed payback_periods: 3.0000
- IRR roots (annual effective): 0.2498; unique: True
- Reconciliation tests run: sources_uses
- **FLAG NPV_MISMATCH:** Claimed NPV 48500000.00 vs recomputed 40773420.71 (declared effective_annual\|first_flow_at_t0=True); no alternative basis explains it.
- **FLAG IRR_MISMATCH:** Claimed IRR 0.2800 vs recomputed 0.2498 (effective_annual).
- **FLAG PAYBACK_MISMATCH:** Claimed payback 2.50 years vs recomputed 3.00 years.
- **FLAG SOURCES_USES_UNBALANCED:** Sources 90000000.00 vs uses 105000000.00 (difference -15000000.00).

## Number spot-check (label truthfulness)

Supported: 0.0% of 12 sampled numbers; decision-critical numbers unsupported: 9

| Value | Where | Claimed label | Verdict | Decision-critical | Note |
|---|---|---|---|---|---|
| 300 billion DZD | L20 | none | unsupported | yes | No source or label anywhere in the document. |
| 40% in year 2 | L16 | none | unsupported | yes | No source or label anywhere in the document. |
| 5,000,000 bottles per year | L16 | none | unsupported | yes | No source or label anywhere in the document. |
| 12% | L24 | none | unsupported | yes | No source or label anywhere in the document. |
| 35% per year | L6 | none | unsupported | yes | No source or label anywhere in the document. |
| -100,000,000 | L28 | none | unsupported | yes | No source or label anywhere in the document. |
| 60,000,000 DZD | L35 | none | unsupported | no | No source or label anywhere in the document. |
| 30,000,000 DZD | L35 | none | unsupported | no | No source or label anywhere in the document. |
| 70,000,000 DZD | L35 | none | unsupported | no | No source or label anywhere in the document. |
| 48,500,000 DZD | L10 | none | unsupported | yes | No source or label anywhere in the document. |
| 2.5 years | L12 | none | unsupported | yes | No source or label anywhere in the document. |
| 28% | L11 | none | unsupported | yes | No source or label anywhere in the document. |

## Source verification

None.

## Detailed findings (all checks)

| ID | Check | Severity | Status | Where | Gap / note |
|---|---|---|---|---|---|
| A1 | Decision and decision-maker stated | critical | PARTIAL | L6 | Decision is implied ('investors go ahead') but the decision-maker, decision and decision date are not stated. |
| A2 | Study parameters declared | major | FAIL | L6, L24 | Only geography and currency are stated; base date, horizon, implementation date and stage are missing. |
| A3 | Decision brief complete | major | FAIL | L16 | Brief covers product and capacity only; customers, ownership, target return, constraints, alternatives, decision date absent. |
| A4 | Scope defined (inside and outside) | minor | FAIL | - | No in/out-of-scope statement. |
| A5 | Preliminary screen of fatal constraints | major | FAIL | - | No screening of fatal constraints. |
| A6 | Depth tier declared and honestly matched | major | FAIL | - | No depth tier declared and content is below even the screen-tier package. |
| B1 | Assumptions ledger exists | critical | FAIL | - | No assumptions ledger or list of assumptions. |
| B2 | Six-label classification applied | critical | FAIL | - | No classification labels anywhere. |
| B3 | Labels are truthful (spot-check) | critical | FAIL | L20 | 0% of sampled numbers are traceable; every decision-critical number is unsupported (see spot-check table). |
| B4 | Source records complete | major | FAIL | - | No sources cited at all. |
| B5 | Source quality and currency flagged | major | FAIL | - | No sources, so currency/locality cannot be shown; market value asserted without any source. |
| B6 | Decision-critical estimates cross-checked | major | FAIL | - | No cross-checking of any estimate. |
| B7 | Evidence cut-off date stated | major | FAIL | - | No evidence cut-off date. |
| B8 | Input-gap register and status vocabulary | major | FAIL | - | No input-gap register; unknowns are silently filled with numbers. |
| B9 | Evidence plan / source map across categories | minor | FAIL | - | No evidence plan or source map. |
| B10 | No fabricated or unsupported hard claims | critical | FAIL | L16, L6 | Decision-critical claims (market worth, 40% share, permits obtained) have no source and are not labelled as assumptions. |
| C1 | Market boundaries explicit | major | FAIL | L20 | Market size asserted with no boundaries or definition. |
| C2 | Top-down and bottom-up triangulation | major | FAIL | - | Headline market number only. |
| C3 | Customer segmentation and willingness to pay | major | FAIL | L20 | No segmentation or price evidence; brand appeal asserted. |
| C4 | Competitors and substitutes mapped | major | FAIL | L20 | No competitor analysis; 'limited competition' is asserted. |
| C5 | Market share plausibility tested | major | FAIL | L16 | 40% share in year 2 asserted with no test against competitor capacity or demand. |
| C6 | Seasonality and geographic differences | minor | FAIL | - | Seasonality and regional differences not addressed. |
| D1 | Operating description complete | major | FAIL | L16 | Only product, annual output and capacity appear; site, process, technology, utilities, raw materials, suppliers absent. |
| D2 | Bottleneck resource and capacity-to-output conversion | major | FAIL | L16 | Capacity is set equal to production; no bottleneck or conversion to saleable output. |
| D3 | Implementation schedule, ramp-up and dependencies | major | FAIL | - | No implementation schedule, ramp-up or dependencies. |
| D4 | Quality, maintenance, logistics, staffing, governance | minor | FAIL | - | No quality, maintenance, logistics, staffing or governance content. |
| D5 | Digital project specifics | minor | N/A | - | Bottled water plant; the document describes no digital component. |
| E1 | Regulatory inventory with status | major | FAIL | - | No licence, permit, zoning or standards inventory. |
| E2 | Environmental, safety and social feasibility | major | FAIL | - | No environmental, safety or social content. |
| E3 | No unsupported compliance claims | critical | FAIL | L6 | Blanket compliance claims with no source or confirmation. |
| E4 | Obligations converted into cost, timeline or risk | major | FAIL | - | No obligations identified, so none traced to costs, schedule or risks. |
| F1 | Nominal vs real basis and inflation | critical | FAIL | - | Nominal/real basis and inflation never stated. |
| F2 | Explicit tax, VAT, FX, financing, depreciation, working-capital treatment | major | FAIL | L35 | Only currency and a bank loan amount appear; tax, VAT, FX, depreciation, financing terms and working-capital treatment are missing. |
| F3 | Time granularity (monthly build/ramp, annual after) | major | FAIL | L24 | Annual-only projection with no monthly build/ramp-up. |
| F4 | Sources and uses, startup costs, contingency, funding gap | critical | FAIL | L35 | Sources (90M) do not equal uses (105M); no itemised startup costs beyond three lines, no contingency, no funding gap statement. |
| F5 | Revenue build: drivers, ramp-up, seasonality, collection timing | major | FAIL | - | No revenue drivers, ramp, seasonality or collection timing; only net cash flows shown. |
| F6 | Cost build: variable/fixed, staffing, maintenance, marketing, insurance | major | FAIL | - | No cost build (variable/fixed, staffing, maintenance, marketing, insurance). |
| F7 | Taxes, working capital, replacement capex, closure/terminal costs modelled | major | FAIL | L35 | Only a working-capital use of funds; no tax, replacement capex or closure costs. |
| F8 | Statements and schedules | critical | PARTIAL | L26 | Only a net cash-flow series is given; no income statement and no debt schedule although a bank loan exists. |
| F9 | Metric set reported | major | PARTIAL | L10 | Only NPV, IRR and payback are reported; margins, break-even, minimum cash, DSCR and MIRR are absent. |
| F10 | Discount rate documented and period-consistent | critical | FAIL | L24 | Rate stated (12%) but no basis, derivation or period conversion; reported NPV does not reproduce from it. |
| F11 | IRR and break-even handled correctly | major | PARTIAL | L11-12 | IRR is unique (one sign change) but no basis is stated and no break-even is reported. |
| F12 | Model reconciliation | critical | FAIL | L35 | Reconciliation fails: sources of funds (90M) differ from uses (105M); the initial outflow (100M) matches neither. |
| F13 | Independent recalculation of headline metrics | critical | FAIL | L10, L12 | NPV, IRR and payback all differ from the independent recalculation (40.8M vs 48.5M; 25.0% vs 28%; 3.0 vs 2.5 years). |
| F14 | Financial vs economic/social lens separated | minor | N/A | - | The document makes no economic or social benefit claims. |
| F15 | Model warnings and limitations surfaced | major | FAIL | - | No model checks or warnings section; the unbalanced sources/uses and metric mismatches are not flagged. |
| F16 | Terminal value and horizon treatment | major | FAIL | - | Terminal or residual value treatment not stated. |
| G1 | Conservative, base and upside cases quantified | critical | FAIL | L6 | A single forecast; no conservative or upside case. |
| G2 | Scenario narratives and consistent assumption changes | major | FAIL | - | No scenario narratives. |
| G3 | Sensitivity variable coverage | major | FAIL | - | No sensitivity analysis. |
| G4 | One-way sensitivities and break-even thresholds | major | FAIL | - | No one-way sensitivities or thresholds. |
| G5 | Risk register fields complete | major | FAIL | L39 | Risks named in one sentence; no probability, impact, owner, mitigation, residual risk or trigger. |
| I1 | Recommendation uses a permitted label | critical | PARTIAL | L43 | Recommendation maps to 'proceed' but uses non-standard wording and attaches no conditions. |
| I2 | Thresholds and conditions that would change the decision | critical | FAIL | - | No thresholds or conditions that would change the decision. |
| I3 | Recommendation consistent with the evidence and the model | critical | FAIL | L6, L11-12 | Unconditional recommendation resting on a 35% return claim that contradicts the document's own IRR of 28%. |
| I4 | Conditions precedent, validation, approvals, funding milestones | major | FAIL | - | No conditions precedent, validation experiments, approvals or funding milestones. |
| I5 | 30/60/90-day action plan | major | FAIL | - | No 30/60/90-day plan. |
| I6 | Re-run triggers specified | minor | FAIL | - | No statement of what must be re-run when new evidence arrives. |
| J1 | Decision-oriented executive summary with KPI table | major | PASS | L6, L10 | Summary has a recommendation and a KPI table, though without funding need or minimum cash. |
| J2 | Appendix coverage | major | FAIL | - | No appendices (assumptions, monthly outputs, sources, calculations, risks, sensitivity). |
| J5 | Decision-support disclaimer present | major | FAIL | - | No decision-support disclaimer. |
| J6 | Limitations and professional-review note | major | FAIL | - | No limitations or professional-review note. |
| J7 | Plain language and consistent language | minor | PARTIAL | L10 | NPV, IRR and payback are used without explanation or glossary. |
| J8 | No guarantee-of-profit language | critical | FAIL | L6 | Guarantee and certainty language in the executive summary. |
| J9 | No exposed credentials or private data | major | PASS | - | No credentials or personal data found. |

## Remediation plan

**P1 (blocking)**

- **B1** Assumptions ledger exists: Build the ledger before writing conclusions: one row per material value with value, unit, label, source/rationale. *(standard: Operating rule 3)*
- **B10** No fabricated or unsupported hard claims: Remove or relabel every unsupported claim; obtain written quotes/commitments before citing them. *(standard: Communication and safety)*
- **B2** Six-label classification applied: Add a label column to the ledger and label every material value; re-label anything unsupported as 'assumption'. *(standard: Operating rule 3)*
- **B3** Labels are truthful (spot-check): Re-trace every flagged number to its source or relabel it as an assumption with rationale. *(standard: Operating rule 3; Communication and safety)*
- **E3** No unsupported compliance claims: Rewrite each claim with its source or change to 'pending / to be confirmed by qualified local review'. *(standard: Step 6; Communication and safety)*
- **F1** Nominal vs real basis and inflation: State nominal/real for flows and rate; align them; state inflation by cost/revenue line if different. *(standard: Operating rule 5)*
- **F10** Discount rate documented and period-consistent: Document rate, basis, derivation and conversion (e.g. (1+r)^(1/12)-1 for monthly flows); report the annual equivalent. *(standard: Step 7)*
- **F12** Model reconciliation: Fix the break; add a reconciliation checks sheet that is zero when the model is correct. *(standard: Operating rule 8)*
- **F13** Independent recalculation of headline metrics: Publish the period-by-period cash flows; correct the metrics or the cash flows. *(standard: Operating rule 8; Step 7)*
- **F4** Sources and uses, startup costs, contingency, funding gap: Build sources and uses (they must balance), itemise capex and pre-opening costs, state contingency % and basis, state the funding gap. *(standard: Step 7)*
- **G1** Conservative, base and upside cases quantified: Build the three cases from written narratives and report the same KPIs for each. *(standard: Operating rule 7; Step 8)*
- **I2** Thresholds and conditions that would change the decision: Add the decision thresholds table (driver, base value, NPV = 0 value, action). *(standard: Operating rule 9; Step 10)*
- **I3** Recommendation consistent with the evidence and the model: Align the recommendation with the numbers or explain precisely why not. *(standard: Operating rule 9; Step 10)*
- **J8** No guarantee-of-profit language: Replace guarantees with ranges, probabilities and conditions. *(standard: Purpose; Communication and safety)*

**P2 (important)**

- **A1** Decision and decision-maker stated: Add a decision brief at the front: the decision, the decision-maker, the decision date. *(standard: Operating rule 1; Step 1)*
- **F8** Statements and schedules: Add the missing statements; tie them together (see F12). *(standard: Step 7)*
- **I1** Recommendation uses a permitted label: State one of the five labels and the conditions attached. *(standard: Operating rule 9; Step 10)*
- **A2** Study parameters declared: Add a parameter block (geography, currency, base date, horizon, implementation date, stage) on page 1 of the study. *(standard: Operating rule 1)*
- **A3** Decision brief complete: Write the 11-item decision brief; mark any item that is genuinely unknown as 'not provided'. *(standard: Step 1)*
- **A5** Preliminary screen of fatal constraints: Add a screening table: 7 constraints x result x evidence. Stop and recommend focused validation if any is fatal. *(standard: Step 2)*
- **A6** Depth tier declared and honestly matched: State the depth tier on the cover page and either complete the missing tier components or downgrade the claim. *(standard: Workflow intro; Output structure; Operating rule 10)*
- **B4** Source records complete: Create a source register with the seven fields; add reliability ratings. *(standard: Operating rule 4)*
- **B5** Source quality and currency flagged: Replace or flag weak sources; state why a non-local or older source is used and its effect on confidence. *(standard: Operating rule 4; Communication and safety)*
- **B6** Decision-critical estimates cross-checked: Cross-check price, volume, capex and opex against a second source; otherwise flag as low-confidence. *(standard: Operating rule 4; Step 3)*
- **B7** Evidence cut-off date stated: Add 'Evidence cut-off: <date>' to the cover and the executive summary. *(standard: Communication and safety)*
- **B8** Input-gap register and status vocabulary: Add an input-gap register (item, impact on decision, status, who provides, due date). *(standard: Operating rule 2; Communication and safety)*
- **C1** Market boundaries explicit: Define the market (who, where, what unit, which period) before sizing it. *(standard: Step 4)*
- **C2** Top-down and bottom-up triangulation: Add a bottom-up build from the project's own drivers and reconcile it with the top-down figure. *(standard: Step 4)*
- **C3** Customer segmentation and willingness to pay: Run or cite price-sensitivity evidence (survey, price benchmarks, pilot) per segment. *(standard: Step 4)*
- **C4** Competitors and substitutes mapped: Add a competitor table: name, offer, price, capacity, position, evidence link; add substitutes. *(standard: Step 4)*
- **C5** Market share plausibility tested: Show the arithmetic: demand ceiling, competitors' capacity, resulting attainable share. *(standard: Step 4)*
- **D1** Operating description complete: Complete the technical chapter; list unknown items in the gap register. *(standard: Step 5)*
- **D2** Bottleneck resource and capacity-to-output conversion: Show nameplate capacity -> effective capacity -> saleable output, and the limiting resource. *(standard: Step 5)*
- **D3** Implementation schedule, ramp-up and dependencies: Add a dated schedule, a ramp-up curve and a dependency list. *(standard: Step 5)*
- **E1** Regulatory inventory with status: Build a permit/licence register: item, authority, status, lead time, cost, owner. *(standard: Step 6)*
- **E2** Environmental, safety and social feasibility: Add an environmental and social section; if an item is not relevant say why. *(standard: Step 6)*
- **E4** Obligations converted into cost, timeline or risk: Map each obligation to a model line, schedule milestone or risk entry. *(standard: Step 6)*
- **F15** Model warnings and limitations surfaced: Add a 'model checks and warnings' section. *(standard: Step 7)*
- **F16** Terminal value and horizon treatment: State the approach and show NPV with and without terminal value. *(standard: Step 7; Operating rule 5)*
- **F2** Explicit tax, VAT, FX, financing, depreciation, working-capital treatment: Add a 'financial conventions' section covering the six treatments. *(standard: Operating rule 5)*
- **F3** Time granularity (monthly build/ramp, annual after): Rebuild the first 12-36 months monthly; keep annual summaries for later years. *(standard: Step 7)*
- **F5** Revenue build: drivers, ramp-up, seasonality, collection timing: Rebuild revenue from volume x price drivers with a ramp and collection terms. *(standard: Step 7)*
- **F6** Cost build: variable/fixed, staffing, maintenance, marketing, insurance: Split costs into variable/fixed and add the missing lines. *(standard: Step 7)*
- **F7** Taxes, working capital, replacement capex, closure/terminal costs modelled: Add the missing lines to the cash flow. *(standard: Step 7)*
- **G2** Scenario narratives and consistent assumption changes: Write a narrative per case first, then derive the driver changes from it. *(standard: Step 8)*
- **G3** Sensitivity variable coverage: Add the missing variables to the sensitivity table. *(standard: Step 8)*
- **G4** One-way sensitivities and break-even thresholds: Add a one-way table and the NPV = 0 threshold for price, volume and cost. *(standard: Step 8; Step 10)*
- **G5** Risk register fields complete: Rebuild the register with the seven fields. *(standard: Step 8)*
- **I4** Conditions precedent, validation, approvals, funding milestones: Add the four lists with owners and dates. *(standard: Step 10)*
- **I5** 30/60/90-day action plan: Add a 30/60/90-day plan with owners. *(standard: Step 10)*
- **J2** Appendix coverage: Move detail into appendices and add the missing ones. *(standard: Required output structure)*
- **J5** Decision-support disclaimer present: Insert the sentence verbatim in the executive summary and the limitations section. *(standard: Communication and safety)*
- **J6** Limitations and professional-review note: Add a limitations section naming the professional reviews required. *(standard: Operating rule 10)*

**P3 (improve)**

- **F11** IRR and break-even handled correctly: Use the recalc script's IRR roots; add caveats; report break-even with contribution per unit. *(standard: Step 7)*
- **F9** Metric set reported: Add the missing metrics from the cash-flow series. *(standard: Step 7)*
- **A4** Scope defined (inside and outside): Add an in/out-of-scope paragraph (e.g. land purchase excluded, taxes on dividends excluded). *(standard: Step 1)*
- **B9** Evidence plan / source map across categories: Add a source map table with one row per category and the evidence status. *(standard: Step 3)*
- **C6** Seasonality and geographic differences: Add a monthly seasonality index to the revenue build or justify its absence. *(standard: Step 4)*
- **D4** Quality, maintenance, logistics, staffing, governance: Add operating-model paragraphs for the missing items. *(standard: Step 5)*
- **I6** Re-run triggers specified: Add a table: evidence event -> part of the model to re-run. *(standard: Step 10)*
- **J7** Plain language and consistent language: Add a short glossary and unify the language. *(standard: Communication and safety)*

After corrections, re-run the audit on the revised document: the score is only valid for the exact version audited (sha256 0bb65e7708e6...).

## Limits of this audit

- This audit checks conformance to a documentation and method standard. It does not validate that the project will succeed, and it does not replace investment, legal, tax, engineering, environmental or regulatory review by qualified professionals.
- Method: text extraction, signal precheck (navigation only), full read by an AI auditor, per-check judgement with verbatim evidence verified by script, independent recalculation of financial metrics, deterministic scoring.
- Checklist derived from the standard's SKILL.md only; its reference files were not available when the checklist was written.
- Checks excluded by tier/profile: 3.
- Source verification shortfall: The document cites no sources, so there is nothing to verify (see B4).
- Scoring warning: Red flags not logged that may apply (decide for each, log or ignore): RF-05 <- F10; RF-07 <- F1; RF-09 <- F16; RF-10 <- I3; RF-11 <- C5; RF-13 <- B5; RF-14 <- B4,B6; RF-15 <- A6,J6

## Evidence log

**A1** Decision and decision-maker stated: PARTIAL
- L6: "We recommend that the investors go ahead."

**A2** Study parameters declared: FAIL
- L6: "build a bottled water plant in Setif"
- L24: "All amounts are in DZD."

**A3** Decision brief complete: FAIL
- L16: "The plant will produce 5,000,000 bottles per year."

**B3** Labels are truthful (spot-check): FAIL
- L20: "The Algerian bottled water market is worth 300 billion DZD."

**B10** No fabricated or unsupported hard claims: FAIL
- L16: "our market share will reach 40% in year 2"
- L6: "All permits have been obtained"

**C1** Market boundaries explicit: FAIL
- L20: "The Algerian bottled water market is worth 300 billion DZD."

**C3** Customer segmentation and willingness to pay: FAIL
- L20: "Customers love our brand."

**C4** Competitors and substitutes mapped: FAIL
- L20: "Competition is limited."

**C5** Market share plausibility tested: FAIL
- L16: "our market share will reach 40% in year 2"

**D1** Operating description complete: FAIL
- L16: "Capacity is 5,000,000 bottles."

**D2** Bottleneck resource and capacity-to-output conversion: FAIL
- L16: "Capacity is 5,000,000 bottles."

**E3** No unsupported compliance claims: FAIL
- L6: "All permits have been obtained and the plant is fully compliant with all regulations."

**F2** Explicit tax, VAT, FX, financing, depreciation, working-capital treatment: FAIL
- L35: "bank loan 30,000,000 DZD"

**F3** Time granularity (monthly build/ramp, annual after): FAIL
- L24: "The projections are annual."

**F4** Sources and uses, startup costs, contingency, funding gap: FAIL
- L35: "Sources of funds: equity 60,000,000 DZD and bank loan 30,000,000 DZD."

**F7** Taxes, working capital, replacement capex, closure/terminal costs modelled: FAIL
- L35: "working capital 10,000,000 DZD"

**F8** Statements and schedules: PARTIAL
- L26: "\| Year \| Cash flow (DZD) \|"

**F9** Metric set reported: PARTIAL
- L10: "\| NPV \| 48,500,000 DZD \|"

**F10** Discount rate documented and period-consistent: FAIL
- L24: "The discount rate is 12%."

**F11** IRR and break-even handled correctly: PARTIAL
- L11-12: "IRR \| 28% \| \| Payback \| 2.5 years"

**F12** Model reconciliation: FAIL
- L35: "Uses of funds: equipment 70,000,000 DZD, building 25,000,000 DZD and working capital 10,000,000 DZD."

**F13** Independent recalculation of headline metrics: FAIL
- L10: "\| NPV \| 48,500,000 DZD \|"
- L12: "\| Payback \| 2.5 years \|"

**G1** Conservative, base and upside cases quantified: FAIL
- L6: "will definitely return 35% per year"

**G5** Risk register fields complete: FAIL
- L39: "The main risks are competition and water supply."

**I1** Recommendation uses a permitted label: PARTIAL
- L43: "Investors should invest now."

**I3** Recommendation consistent with the evidence and the model: FAIL
- L6: "will definitely return 35% per year"
- L11-12: "IRR \| 28% \| \| Payback \| 2.5 years"

**J1** Decision-oriented executive summary with KPI table: PASS
- L6: "We recommend that the investors go ahead."
- L10: "\| NPV \| 48,500,000 DZD \|"

**J7** Plain language and consistent language: PARTIAL
- L10: "\| NPV \| 48,500,000 DZD \|"

**J8** No guarantee-of-profit language: FAIL
- L6: "The project is a guaranteed success: it is risk-free and will definitely return 35% per year."

