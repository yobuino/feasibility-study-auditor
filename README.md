# feasibility-study-auditor

**Check whether a feasibility study or business plan was built to a professional standard, before it reaches a bank, an investor or a board.**

A skill for Claude. It does not judge whether your project is a good idea. It checks that the document was built the way a rigorous study should be.

### What a typical audit finds

On the included sample study ([full report](examples/weak-study/audit_report.md)):

| Claimed in the document | Recomputed by the tool |
|---|---|
| NPV 48.5M DZD | 40.8M DZD |
| IRR 28% | 25.0% |
| Payback 2.5 years | 3.0 years |
| Funding sources = uses | 90M vs 105M (does not balance) |

Result: **Does not conform, score 8/100**, with a prioritized list of fixes.

### Why you can trust the result

- **68 checks**, each traced to a rule of the standard, with explicit pass/partial/fail criteria
- **Every finding cites the document**: each quote is verified by script against the text
- **Independent recalculation** of NPV, IRR, payback, break-even and DSCR
- **Score and verdict computed by code**, not written by the AI
- Open about its limits (see "Known limits" below)

It answers one question: *"Was this document built the way our standard requires?"* It does **not** judge whether the project is a good idea.

## What it does

| Layer | How | Why it is not left to chance |
|---|---|---|
| Standard | 68 checks in `references/checks.json`, each traced to a rule or step of the standard, with explicit Pass / Partial / Fail criteria, severity and fix | Counts are literal ("at least 9 of 11 items"), not impressions |
| Evidence | Every judgment cites `L<line>` + a verbatim quote from `document.txt` | `score_audit.py` rejects any quote that is not in the document or not at the cited line |
| Finance | `financial_recalc.py` recomputes NPV, all IRR roots, MIRR, payback, break-even, DSCR; detects annual-rate-on-monthly-flows; tests sources = uses, cash roll-forward, balance sheet | Reported numbers are compared with recomputed ones within stated tolerances |
| Consistency | Status cannot contradict the recalculation, the number spot-check or the source verification | Forced red flags; B3 must equal the computed spot-check result |
| Verdict | Score, coverage and verdict computed by code (`references/scoring-and-verdict.md`) | Same findings give the same verdict every time |
| Output | Markdown (optionally Word) report: verdict, priority gaps with fixes, scorecard, red flags, recalculation, spot-check, evidence log, limits | |

Verdicts: **Conforms**, **Conforms with gaps**, **Partially conforms**, **Does not conform**, **Inconclusive**.

## Layout

```
SKILL.md                      instructions Claude follows (workflow, rules)
references/checks.json        single source of truth: 68 checks + 15 red flags
references/standard-checklist.md   generated human-readable checklist
references/findings-schema.md      format of findings.json
references/scoring-and-verdict.md  score and verdict rules
references/red-flags.md            how to confirm each red flag
references/standard-source.md      the audited standard (verbatim copy)
scripts/extract_text.py       docx/pdf/xlsx/csv/md/txt/pptx -> line-addressable text
scripts/precheck.py           regex signals per check (navigation only; EN + FR)
scripts/financial_recalc.py   independent recalculation and reconciliation
scripts/score_audit.py        validation + score + verdict
scripts/build_report.py       report (md, optional docx via pandoc)
scripts/render_checklist.py   regenerate standard-checklist.md
scripts/check_standard_drift.py  detects changes in the audited standard
assets/                       signal patterns, templates
examples/weak-study/          complete worked audit (input, findings, result, report)
evals/                        test prompts and fixtures
tests/                        unit tests (python -m unittest discover -s tests)
```

## Install

- **Claude.ai / Claude app:** zip the folder (the folder itself at the root of the zip) and upload it under *Settings > Capabilities > Skills*, or upload the `.skill` file.
- **Claude Code:** copy the folder to `~/.claude/skills/feasibility-study-auditor/` (or `.claude/skills/` in a project).

Requirements: Python 3.8+. The core scripts use only the standard library. Optional: `python-docx`, `openpyxl`, `pypdf` or `poppler-utils` (PDF), `pandoc` (Word report).

## Use

Ask Claude, for example:
- "Audit this feasibility study against our standard" (attach the .docx/.pdf and the .xlsx model)
- "Check this business plan before it goes to the bank"
- "Is this study built to the standard? Use the full tier."

Claude follows `SKILL.md`: extract text, precheck, read in full, recalculate the finance, spot-check numbers and sources, write `findings.json`, validate and score, build the report.

Run the scripts by hand if you prefer:

```bash
python3 scripts/extract_text.py study.docx model.xlsx --out audit/
python3 scripts/precheck.py audit/document.txt --out audit/signals.json
# ... write audit/findings.json and audit/recalc_input.json ...
python3 scripts/financial_recalc.py audit/recalc_input.json --out audit/recalc_result.json
python3 scripts/score_audit.py audit/findings.json --document audit/document.txt --recalc audit/recalc_result.json --out audit/audit_result.json
python3 scripts/build_report.py audit/audit_result.json audit/findings.json --recalc audit/recalc_result.json --out audit/audit_report.md
```

## Tiers and document types

- **Tier** (`screen`, `standard`, `full`) selects which checks apply (20, 65 and 67 checks). A document is audited against the tier it claims; if it claims none it is audited at `standard` and check A6 records that.
- **Document type** `business_plan` excludes the alternatives check (H1) and applies wording adaptations noted in the checklist.

## Known limits (read before relying on it)

1. The checklist was derived **from the standard's SKILL.md only**. Its reference files (`methodology.md`, `financial-model.md`, `market-research.md`, `sector-adapters.md`, `report-template.md`, `quality-checklist.md`, `input-schema.yaml`, `feasibility_model.py`) were not available. Add their requirements to `checks.json` if they exist.
2. Judgments on content (is the market definition adequate? are quotes really independent?) are made by an AI reading the text. The scripts constrain and verify the judgment; they cannot replace a human reviewer for high-stakes documents.
3. Precheck patterns cover English and French. Arabic documents are audited by reading only.
4. The recalculation needs period-by-period cash flows printed in the document or workbook. Without them F13 fails by design (not verifiable).
5. Source verification needs web access in the Claude session; otherwise it is recorded as `not_attempted` with a reason.
6. This verifies conformance to a method standard. It does not validate that a project will succeed and is not investment, legal, tax, engineering or regulatory advice.

## Maintaining

1. Edit `references/checks.json`, then `python3 scripts/render_checklist.py` and `python3 -m unittest discover -s tests`.
2. When the standard changes: `python3 scripts/check_standard_drift.py path/to/new/SKILL.md` (exit 3 = re-derive), then bump `checklist_version`.
3. The standard copy was hashed at derivation: `sha256 5bdacde95c01...` (full hash in `checks.json`).

## License

MIT (replace the copyright holder in `LICENSE` with your organisation, or choose another license).
