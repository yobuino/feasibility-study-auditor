# findings.json schema

`assets/findings-template.json` is a ready-to-fill skeleton. All strings are plain text.

## meta (all required unless marked optional)

| Field | Values |
|---|---|
| `document` | Name/title of the audited document |
| `doc_type` | `feasibility_study` or `business_plan` |
| `tier_assessed` | `screen`, `standard`, `full` |
| `tier_claimed` | `screen`, `standard`, `full`, or `"none"` (what the document claims for itself) |
| `audit_date` | `YYYY-MM-DD` |
| `document_sha256` | optional but recommended: `document_sha256` from `extraction_report.json`; the scorer refuses a mismatch |
| `files_reviewed`, `files_not_provided` | lists of file names (the second feeds the report's limits section) |
| `extraction_warnings` | optional list copied from the extraction report |
| `spot_check_shortfall_reason` | only when fewer than the minimum numbers could be sampled |
| `source_verification_shortfall_reason` | only when fewer than 3 sources could be verified (e.g. the document cites none) |

## checks (one entry per check required for the tier)

```json
{
  "id": "F10",
  "status": "partial",
  "evidence": [{"location": "L24", "quote": "The discount rate is 12%.", "note": "optional"}],
  "gap": "Rate stated but no basis, derivation or period conversion.",
  "searched_for": ["WACC", "effective annual"],
  "na_reason": "",
  "missing_artifact": "",
  "note": ""
}
```

| status | evidence | other required fields |
|---|---|---|
| `pass` | at least one verbatim quote (absence-type checks E3/J8/J9: or `searched_for` with 3+ terms) | no `gap` (a gap means `partial`) |
| `partial` | at least one quote showing what IS present | `gap` of 20+ characters |
| `fail` | optional | `gap` of 20+ characters; if no evidence, `searched_for` with 2+ terms |
| `not_applicable` | none | `na_reason` (15+ chars); only checks with a `conditional` clause (D5, F14) |
| `not_assessable` | at least one quote where the document points at the missing artifact | `missing_artifact`; only model-dependent checks (F3 to F8, F12, F13, F15) |

`location` is `L120` or `L120-128` (line numbers of `document.txt`, max 60 lines). The quote must be found, after whitespace/markdown normalisation, within 2 lines of the location. Use `...` to join fragments from the same place. Each fragment needs 12+ characters.

## red_flags

```json
{"id": "RF-04", "confirmed": true, "location": "L10", "quote": "NPV | 48,500,000 DZD",
 "source_artifact": "recalc_result.json", "explanation": "NPV is 48.5M claimed but 40.8M recomputed."}
```
- Confirmed: `explanation` of 30+ chars plus either a verbatim `quote` + `location` or a `source_artifact`. At least one linked check must be `partial`/`fail`.
- Dismissed: `confirmed: false` with `dismissed_reason` of 40+ chars.
- Red flags implied by the recalculation (`red_flags_implied`) must be present.

## number_spot_check (minimum 10; 5 for screen)

```json
{"value": "300 billion DZD", "location": "L20", "claimed_label": "none",
 "verdict": "unsupported", "decision_critical": true, "note": "No source."}
```
`claimed_label`: `user_input`, `primary_source`, `secondary_source`, `benchmark`, `assumption`, `calculated`, `none`.
`verdict`: `supported` (label matches evidence and the number traces to it), `mislabeled`, `unsupported`, `not_labeled`.
B3 must equal: pass if 90%+ supported and no decision-critical non-supported; partial if 70%+ and none decision-critical; else fail.

## source_verification (minimum 3 decision-critical sources)

```json
{"source": "ONS 2024 bottled water statistics", "method": "web_search", "result": "confirmed",
 "decision_critical": true, "note": "Figure matches table 4."}
```
`result`: `confirmed`, `mismatch`, `not_found`, `unreachable`, `not_attempted`. A decision-critical `mismatch` or `not_found` requires RF-14 and bars B4 from passing.
