#!/usr/bin/env python3
"""
precheck.py - cheap, deterministic NAVIGATION aid for the audit.

It scans document.txt with the regex detectors in assets/signal_patterns.json and
maps hits to the checks in references/checks.json. The output tells the auditor
WHERE to read first and which sections look absent.

IMPORTANT: signals are LEADS, never verdicts.
  * A hit does not prove a requirement is met (the word "risk register" can appear in a
    sentence that says there is none).
  * No hit does not prove it is absent (the document may be in Arabic, or use other words).
The auditor must read the document and decide each check from the text itself.

Usage:
    python3 precheck.py <document.txt> [--out signals.json] [--tier standard]
"""
import argparse
import json
import os
import re
import sys
import unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NEGATIVE = {"guarantee", "compliance_claims", "confidential"}  # a HIT here is the concern

SENS_VARS = {
    "price": r"\b(price|prix|tariff|tarif|selling price)\b",
    "volume_utilisation": r"\b(volume|utili[sz]ation|demand|quantit|sales units|taux d.utilisation)\w*",
    "variable_cost": r"\b(variable cost|cost of goods|COGS|input cost|raw material cost|coûts? variables?|matières)\b",
    "fixed_cost": r"\b(fixed cost|overheads?|opex|operating cost|coûts? fixes?|charges fixes?)\b",
    "capex": r"\b(capex|capital (cost|expenditure)|investment cost|investissement)\b",
    "launch_delay": r"\b(delay|launch (date|timing)|start[- ]up (date|delay)|retard|décalage)\b",
    "working_capital": r"\b(working capital|receivable|payable|collection|BFR|fonds de roulement|délai de paiement)\b",
    "exchange_rate": r"\b(exchange[- ]rate|FX|currency|taux de change|devise)\b",
    "inflation": r"\b(inflation|escalation|indexation)\b",
    "tax": r"\b(tax|impôt|IBS|fiscal)\w*",
    "interest_rate": r"\b(interest rate|cost of debt|borrowing cost|taux d.intérêt)\b",
    "exit_terminal": r"\b(exit|terminal|residual value|valeur (terminale|résiduelle))\b",
}
RISK_FIELDS = {
    "probability": r"\b(probabilit\w+|likelihood|chance)\b",
    "impact": r"\b(impact|severity|consequence|gravité)\b",
    "early_warning": r"\b(early[- ]warning|leading indicator|indicator|signal d.alerte|indicateur)\b",
    "owner": r"\b(owner|responsible|accountable|responsable)\b",
    "mitigation": r"\b(mitigation|response|countermeasure|mesure|atténuation)\b",
    "residual": r"\b(residual|résiduel)\w*",
    "trigger": r"\b(trigger|threshold for action|déclencheur)\b",
}
REC_LABELS = {
    "proceed": r"(?<!not )(?<!do not )\bproceed\b(?! subject| with condition)",
    "proceed_subject_to_conditions": r"\bproceed (subject to|with) conditions?\b",
    "revise_and_retest": r"\brevise and re-?test\b",
    "pilot": r"\bpilot\b",
    "do_not_proceed": r"\b(do not|don.t) proceed\b",
}
LABELS_STRICT = ["user_input", "primary_source", "secondary_source", "benchmark", "assumption", "calculated"]
KPI_TERMS = [r"\bNPV\b|\bVAN\b", r"\bIRR\b|\bTRI\b", r"payback|récupération", r"funding|financing need|investment|besoin",
             r"margin|marge", r"DSCR", r"break-?even|seuil", r"cash|trésorerie"]
DISCLAIMER = "decision support, not investment, legal, tax, engineering, or regulatory advice"


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower().replace("\u2019", "'")
    s = re.sub(r"[*_`|]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def snippet(line, m, width=170):
    s = line.strip()
    if len(s) <= width:
        return s
    start = max(0, m.start() - width // 2)
    return ("…" if start else "") + s[start:start + width] + "…"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("document")
    ap.add_argument("--out", default=None)
    ap.add_argument("--tier", default="standard", choices=["screen", "standard", "full"])
    ap.add_argument("--max-hits", type=int, default=6)
    a = ap.parse_args()

    checks = json.load(open(os.path.join(ROOT, "references", "checks.json"), encoding="utf-8"))
    pats = json.load(open(os.path.join(ROOT, "assets", "signal_patterns.json"), encoding="utf-8"))["signals"]
    lines = open(a.document, encoding="utf-8").read().splitlines()
    text = "\n".join(lines)

    compiled = {k: [re.compile(p, re.I | re.U) for p in v["patterns"]] for k, v in pats.items()}
    sig = {}
    for k, regs in compiled.items():
        hits, count, linenos = [], 0, []
        for i, ln in enumerate(lines, 1):
            if ln.startswith("[["):
                continue
            for r in regs:
                m = r.search(ln)
                if m:
                    count += len(r.findall(ln)) if r.groups == 0 else 1
                    linenos.append(i)
                    if len(hits) < a.max_hits:
                        hits.append({"line": i, "text": snippet(ln, m)})
                    break
        sig[k] = {"count": count, "lines_with_hits": len(linenos), "first_lines": linenos[:25], "hits": hits}

    derived = {}
    # strict label usage
    lab = {}
    for L in LABELS_STRICT:
        pat = re.compile(r"\b" + L.replace("_", r"[_ ]") + r"\b", re.I)
        lab[L] = sum(1 for ln in lines if pat.search(ln) and not ln.startswith("[["))
    derived["label_strict_line_counts"] = lab
    derived["labels_strict_total"] = sum(lab.values())

    # exact disclaimer
    derived["disclaimer_exact_found"] = DISCLAIMER in norm(text)
    sig["disclaimer_exact"]["count"] = 1 if derived["disclaimer_exact_found"] else 0

    # KPI table blocks
    blocks, cur = [], []
    for i, ln in enumerate(lines, 1):
        if ln.lstrip().startswith("|"):
            cur.append((i, ln))
        else:
            if cur:
                blocks.append(cur)
            cur = []
    if cur:
        blocks.append(cur)
    kpi = []
    for b in blocks:
        t = " ".join(x[1] for x in b)
        hit = sum(1 for p in KPI_TERMS if re.search(p, t, re.I))
        if hit >= 3 and len(b) <= 30:
            kpi.append({"first_line": b[0][0], "last_line": b[-1][0], "kpi_terms_matched": hit})
    derived["kpi_table_candidates"] = kpi
    sig["kpi_table"]["count"] = len(kpi)

    # sensitivity variable coverage (window after each 'sensitivity' line)
    sens_lines = sig["sensitivity"]["first_lines"]
    found_vars = set()
    for ln_no in sens_lines:
        window = "\n".join(lines[ln_no - 1: ln_no + 60])
        for v, p in SENS_VARS.items():
            if re.search(p, window, re.I):
                found_vars.add(v)
    derived["sensitivity_variables_found"] = sorted(found_vars)
    derived["sensitivity_variables_missing"] = sorted(set(SENS_VARS) - found_vars) if sens_lines else sorted(SENS_VARS)
    derived["sensitivity_note"] = "Words found within 60 lines after a 'sensitivity' mention; confirm in the actual table."

    # risk register field coverage
    rr_lines = sig["risk_register"]["first_lines"]
    rr_found = set()
    for ln_no in rr_lines:
        window = "\n".join(lines[ln_no - 1: ln_no + 80])
        for v, p in RISK_FIELDS.items():
            if re.search(p, window, re.I):
                rr_found.add(v)
    derived["risk_register_fields_found"] = sorted(rr_found)
    derived["risk_register_fields_missing"] = sorted(set(RISK_FIELDS) - rr_found) if rr_lines else sorted(RISK_FIELDS)

    # recommendation labels
    recs = {k: len(re.findall(p, text, re.I)) for k, p in REC_LABELS.items()}
    derived["recommendation_label_mentions"] = recs
    derived["recommendation_note"] = "'pilot' and 'proceed' are common words: read the recommendation section to see which one is actually the verdict."

    # scenario coverage
    derived["scenario_cases_with_hits"] = [k.replace("scenario_", "") for k in ("scenario_conservative", "scenario_base", "scenario_upside") if sig[k]["count"]]

    # URLs and years
    urls = sorted(set(re.findall(r"https?://[^\s)>\]|]+", text)))
    derived["unique_urls"] = len(urls)
    derived["urls_sample"] = urls[:40]
    years = [int(y) for y in re.findall(r"\b(19[89]\d|20[0-4]\d)\b", text)]
    derived["latest_year_mentioned"] = max(years) if years else None
    derived["year_histogram_top"] = Counter(years).most_common(8)

    # numbers and structure
    derived["numeric_tokens"] = len(re.findall(r"\b\d[\d,.\s]*\d\b|\b\d\b", text))
    derived["percent_tokens"] = len(re.findall(r"\d\s?%", text))
    derived["table_rows"] = sum(1 for ln in lines if ln.lstrip().startswith("|"))
    derived["tables_or_sheets"] = sum(1 for ln in lines if ln.startswith("[[TABLE") or ln.startswith("[[SHEET"))
    derived["words"] = len(re.findall(r"\w+", text))
    derived["lines"] = len(lines)
    derived["headings"] = [{"line": i, "text": ln[:100]} for i, ln in enumerate(lines, 1) if re.match(r"#{1,3} ", ln)][:80]

    # per-check hints
    per_check = {}
    for c in checks["checks"]:
        keys = c["signals"]
        present = [k for k in keys if sig[k]["count"] > 0]
        if any(k in NEGATIVE for k in keys):
            hint = "concern_hits_found" if present else "no_concern_hits"
        elif not keys:
            hint = "no_detector"
        elif len(present) == 0:
            hint = "none_found"
        elif len(present) == len(keys):
            hint = "all_found"
        else:
            hint = "some_found"
        per_check[c["id"]] = {
            "title": c["title"], "in_tier": a.tier in c["tiers"], "hint": hint,
            "signals_present": present, "signals_absent": [k for k in keys if k not in present],
            "first_lines": sorted({ln for k in present for ln in sig[k]["first_lines"][:3]})[:8],
        }

    out = {"document": os.path.abspath(a.document), "tier_assumed_for_hints": a.tier,
           "warning": "Signals are leads, not verdicts. Read the document to decide every check.",
           "derived": derived, "per_check": per_check, "signals": sig}
    out_path = a.out or os.path.join(os.path.dirname(os.path.abspath(a.document)), "signals.json")
    json.dump(out, open(out_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)

    # console summary
    print("Precheck on %s (%d lines, %d words). Written: %s" % (a.document, derived["lines"], derived["words"], out_path))
    cnt = Counter(v["hint"] for v in per_check.values() if v["in_tier"])
    print("Hints for checks in tier '%s': %s" % (a.tier, dict(cnt)))
    absent = [cid for cid, v in per_check.items() if v["in_tier"] and v["hint"] == "none_found"]
    print("Checks with NO signal found (read carefully; likely fail): %s" % (", ".join(absent) or "-"))
    concern = [cid for cid, v in per_check.items() if v["hint"] == "concern_hits_found"]
    print("Red-flag detectors that fired (verify): %s" % (", ".join(concern) or "-"))
    print("Exact disclaimer sentence found:", derived["disclaimer_exact_found"])
    print("Scenario cases with hits:", derived["scenario_cases_with_hits"] or "none")
    print("Sensitivity variables near 'sensitivity':", len(derived["sensitivity_variables_found"]), "of 12")
    print("Risk-register fields near 'risk register':", len(derived["risk_register_fields_found"]), "of 7")


if __name__ == "__main__":
    main()
