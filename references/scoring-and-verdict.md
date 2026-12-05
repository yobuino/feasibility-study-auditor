# Scoring and verdict

All numbers are computed by `scripts/score_audit.py`; never by hand.

**Weights:** critical 3, major 2, minor 1. **Points:** pass 1, partial 0.5, fail 0.
`not_applicable` and `not_assessable` are removed from the denominator.

- `score = 100 x sum(weight x points) / sum(weight of assessed checks)`
- `coverage = 100 x assessed weight / (required weight - not_applicable weight)`

**Required checks** are those whose tiers include the tier assessed, minus `not_required` checks for the business-plan profile.

**Verdict (first matching rule wins):**

| Order | Condition | Verdict |
|---|---|---|
| 1 | coverage < 60 | Inconclusive |
| 2 | any confirmed blocker red flag (RF-03, 04, 05, 06, 10, 12, 14) | Does not conform |
| 3 | 3 or more critical fails, or score < 50 | Does not conform |
| 4 | 1 or 2 critical fails, or score < 70, or any confirmed major red flag | Partially conforms |
| 5 | score >= 85, at most 1 critical partial, no critical check not assessable, coverage >= 80, no confirmed red flag | Conforms |
| 6 | otherwise | Conforms with gaps |

**Priority of actions:** P1 = critical fail or a check linked to a confirmed blocker; P2 = critical partial or major fail or any not-assessable check; P3 = everything else.

**What the verdict means**
- *Conforms:* built to the standard; still not a guarantee that the project succeeds.
- *Conforms with gaps:* sound structure, fix the listed gaps before relying on it externally.
- *Partially conforms:* material parts of the method are missing or wrong; do not circulate externally yet.
- *Does not conform:* not built to the standard, or contains an integrity problem (numbers that do not reconcile, unsourced facts, guarantee language). Rework.
- *Inconclusive:* too little could be assessed (e.g. model not provided). Obtain the material and re-audit.

Scores are comparable only for the same tier and document type.
