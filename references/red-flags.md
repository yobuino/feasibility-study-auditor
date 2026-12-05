# Red flags

A red flag is an integrity problem that matters beyond a missing section. Log it in `findings.json` (`confirmed: true`) only with proof: a verbatim quote or a recalculation artifact. If you considered one and it does not apply, dismiss it with a reason.

| ID | Severity | What to look for | How to confirm |
|---|---|---|---|
| RF-01 | major | "guaranteed", "risk-free", "will definitely", "cannot fail", certainty about returns | Quote the sentence |
| RF-02 | major | One forecast presented as THE outcome | Quote + G1 fail |
| RF-03 | blocker | Sources != uses; cash does not roll forward; balance sheet does not balance | `financial_recalc.py` reconciliation flags |
| RF-04 | blocker | Reported NPV/IRR/MIRR/payback/break-even/DSCR differ from recomputation beyond tolerance (NPV 1%, IRR 0.1 pp, payback 0.1 period) | `financial_recalc.py` comparisons |
| RF-05 | blocker | Annual rate used on monthly/quarterly flows; nominal rate treated as effective | `RATE_BASIS_MISMATCH` flag |
| RF-06 | blocker | Market share, supplier quote, permit, tax rate, investor commitment or forecast stated as fact with no source or assumption label | Quote + spot-check table |
| RF-07 | major | Real discount rate on nominal flows or the reverse; inflation applied inconsistently | Quote both statements |
| RF-08 | major | "All permits obtained", "fully compliant" with no source | Quote |
| RF-09 | major | NPV positive only thanks to an undisclosed terminal value | `TERMINAL_VALUE_DRIVES_NPV` or quoted figures |
| RF-10 | blocker | "Proceed" when the document's own base-case NPV/DSCR says otherwise, with no explanation | Quote both |
| RF-11 | major | Share/volume above what competitor capacity or demand allows | Show the arithmetic from document figures |
| RF-12 | blocker | Passwords, keys, personal IDs, bank details in the text | Quote (redact in the report) |
| RF-13 | major | Decision-critical figure from an old, undated or foreign source, unflagged | Quote source line |
| RF-14 | blocker | A decision-critical cited source does not exist or does not say what is claimed | `source_verification` entry |
| RF-15 | major | "Due-diligence ready"/"bankable" without the full-tier package; claims to replace licensed engineers, lawyers, tax or valuation work | Quote |

Blockers cap the verdict at *Does not conform*; major red flags cap it at *Partially conforms*.
