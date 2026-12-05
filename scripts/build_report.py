#!/usr/bin/env python3
"""
build_report.py - turns the validated audit into the deliverable report.

Usage:
    python3 build_report.py audit_result.json findings.json --out audit_report.md
                            [--recalc recalc_result.json] [--extraction extraction_report.json]
                            [--lang en|fr] [--docx]

The verdict, score and counts come ONLY from audit_result.json (computed by score_audit.py).
Nothing in this script re-judges a check.
--docx converts the Markdown with pandoc when pandoc is installed.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

T = {
    "en": {
        "title": "Feasibility Standard Conformance Audit",
        "verdict": "Verdict", "score": "Conformance score", "coverage": "Assessable coverage",
        "doc": "Document audited", "type": "Document type", "tier_a": "Depth tier assessed", "tier_c": "Depth tier claimed by the document",
        "date": "Audit date", "standard": "Standard", "why": "Why this verdict",
        "summary": "Summary", "top": "Priority gaps to fix first", "groups": "Scorecard by area",
        "redflags": "Red flags", "none": "None.", "fin": "Independent financial recalculation",
        "spot": "Number spot-check (label truthfulness)", "src": "Source verification",
        "findings": "Detailed findings (all checks)", "plan": "Remediation plan", "limits": "Limits of this audit",
        "evidence": "Evidence log", "status": "Status", "severity": "Severity", "check": "Check", "where": "Where", "gap": "Gap / note",
        "area": "Area", "n": "Checks", "pass": "Pass", "partial": "Partial", "fail": "Fail", "excl": "Excluded", "score_c": "Score",
        "verdicts": {"Conforms": "Conforms to the standard", "Conforms with gaps": "Conforms with gaps", "Partially conforms": "Partially conforms",
                     "Does not conform": "Does not conform", "Inconclusive": "Inconclusive (not enough could be assessed)"},
        "disclaimer": "This audit checks conformance to a documentation and method standard. It does not validate that the project will succeed, and it does not replace investment, legal, tax, engineering, environmental or regulatory review by qualified professionals.",
        "method": "Method: text extraction, signal precheck (navigation only), full read by an AI auditor, per-check judgement with verbatim evidence verified by script, independent recalculation of financial metrics, deterministic scoring.",
    },
    "fr": {
        "title": "Audit de conformité à la norme d'étude de faisabilité",
        "verdict": "Verdict", "score": "Score de conformité", "coverage": "Couverture évaluable",
        "doc": "Document audité", "type": "Type de document", "tier_a": "Niveau de profondeur évalué", "tier_c": "Niveau déclaré par le document",
        "date": "Date de l'audit", "standard": "Norme", "why": "Motifs du verdict",
        "summary": "Synthèse", "top": "Écarts prioritaires à corriger en premier", "groups": "Tableau de bord par domaine",
        "redflags": "Signaux d'alerte", "none": "Aucun.", "fin": "Recalcul financier indépendant",
        "spot": "Contrôle par échantillon des chiffres (véracité des étiquettes)", "src": "Vérification des sources",
        "findings": "Constats détaillés (tous les contrôles)", "plan": "Plan de correction", "limits": "Limites de cet audit",
        "evidence": "Journal des preuves", "status": "Statut", "severity": "Gravité", "check": "Contrôle", "where": "Localisation", "gap": "Écart / remarque",
        "area": "Domaine", "n": "Contrôles", "pass": "Conforme", "partial": "Partiel", "fail": "Non conforme", "excl": "Exclus", "score_c": "Score",
        "verdicts": {"Conforms": "Conforme à la norme", "Conforms with gaps": "Conforme avec écarts", "Partially conforms": "Partiellement conforme",
                     "Does not conform": "Non conforme", "Inconclusive": "Non concluant (évaluation insuffisante)"},
        "disclaimer": "Cet audit vérifie la conformité à une norme de documentation et de méthode. Il ne garantit pas le succès du projet et ne remplace pas une revue d'investissement, juridique, fiscale, technique, environnementale ou réglementaire par des professionnels qualifiés.",
        "method": "Méthode : extraction du texte, pré-contrôle par signaux (navigation seulement), lecture intégrale par un auditeur IA, jugement par contrôle avec preuves textuelles vérifiées par script, recalcul indépendant des indicateurs financiers, notation déterministe.",
    },
}
STATUS_ICON = {"pass": "PASS", "partial": "PARTIAL", "fail": "FAIL", "not_applicable": "N/A", "not_assessable": "NOT ASSESSABLE"}
PRIO = {1: "P1 (blocking)", 2: "P2 (important)", 3: "P3 (improve)"}


def esc(s):
    return str(s if s is not None else "").replace("|", "\\|").replace("\n", " ")


def fmt(x, nd=4):
    if x is None:
        return "n/a"
    if isinstance(x, bool):
        return str(x)
    if isinstance(x, (int, float)):
        return ("%." + str(nd) + "f") % x
    return str(x)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("audit_result")
    ap.add_argument("findings")
    ap.add_argument("--out", default="audit_report.md")
    ap.add_argument("--recalc", default=None)
    ap.add_argument("--extraction", default=None)
    ap.add_argument("--lang", default="en", choices=["en", "fr"])
    ap.add_argument("--docx", action="store_true")
    a = ap.parse_args()

    R = json.load(open(a.audit_result, encoding="utf-8"))
    F = json.load(open(a.findings, encoding="utf-8"))
    C = json.load(open(os.path.join(ROOT, "references", "checks.json"), encoding="utf-8"))
    recalc = json.load(open(a.recalc, encoding="utf-8")) if a.recalc else None
    ext = json.load(open(a.extraction, encoding="utf-8")) if a.extraction else None
    t = T[a.lang]
    checks = {c["id"]: c for c in C["checks"]}
    rfs = {r["id"]: r for r in C["red_flags"]}
    fm = {f["id"]: f for f in F.get("checks", [])}
    meta = F.get("meta", {})

    L = []
    w = L.append
    w("# %s" % t["title"])
    w("")
    w("| | |")
    w("|---|---|")
    w("| **%s** | %s |" % (t["doc"], esc(R["document"])))
    w("| **%s** | %s |" % (t["type"], R["doc_type"].replace("_", " ")))
    w("| **%s** | %s |" % (t["tier_a"], R["tier_assessed"]))
    w("| **%s** | %s |" % (t["tier_c"], R["tier_claimed"]))
    w("| **%s** | %s |" % (t["date"], esc(meta.get("audit_date"))))
    w("| **%s** | economic-feasibility-studies (SKILL.md sha256 %s...), checklist v%s |" % (t["standard"], R["standard_sha256"][:12], R["checklist_version"]))
    w("")
    w("## %s" % t["verdict"])
    w("")
    w("### %s" % t["verdicts"].get(R["verdict"], R["verdict"]))
    w("")
    w("- **%s:** %.1f / 100" % (t["score"], R["score"]))
    w("- **%s:** %.1f%% of the weighted checks could be assessed" % (t["coverage"], R["coverage_percent"]))
    c = R["counts"]
    w("- Checks: %d pass, %d partial, %d fail, %d not applicable, %d not assessable (of %d required for this tier)" % (
        c["pass"], c["partial"], c["fail"], c["not_applicable"], c["not_assessable"], R["required_checks"]))
    w("- **%s:** %s" % (t["why"], "; ".join(R["verdict_reasons"])))
    if R["critical"]["fail"]:
        w("- Critical checks failed: %s" % ", ".join("%s (%s)" % (i, checks[i]["title"]) for i in R["critical"]["fail"]))
    if R["red_flags_confirmed"]:
        w("- Confirmed red flags: %s" % ", ".join("%s (%s)" % (i, rfs[i]["title"]) for i in R["red_flags_confirmed"]))
    w("")

    w("## %s" % t["top"])
    w("")
    top = [x for x in R["priority_actions"] if x["priority"] <= 2][:8] or R["priority_actions"][:5]
    if not top:
        w(t["none"])
    else:
        w("| # | %s | %s | %s | Fix |" % (t["check"], t["status"], t["gap"]))
        w("|---|---|---|---|---|")
        for i, x in enumerate(top, 1):
            w("| %d | **%s** %s (%s) | %s | %s | %s |" % (i, x["id"], esc(x["title"]), x["severity"], STATUS_ICON.get(x["status"], x["status"]), esc(x["gap"]), esc(x["fix"])))
    w("")

    w("## %s" % t["groups"])
    w("")
    w("| %s | %s | %s | %s | %s | %s |" % (t["area"], t["n"], t["pass"], t["partial"], t["fail"], t["score_c"]))
    w("|---|---|---|---|---|---|")
    for g, v in sorted(R["groups"].items()):
        w("| %s. %s | %d | %d | %d | %d | %s |" % (g, esc(v["name"]), v["n"], v["pass"], v["partial"], v["fail"], "n/a" if v["score"] is None else "%.1f" % v["score"]))
    if R["excluded_checks"]:
        w("")
        w("%s: %s" % (t["excl"], ", ".join("%s (%s)" % (k, v) for k, v in sorted(R["excluded_checks"].items()))))
    w("")

    w("## %s" % t["redflags"])
    w("")
    flags = F.get("red_flags", [])
    if not flags:
        w(t["none"])
    else:
        w("| ID | Red flag | Severity | Confirmed | Evidence / explanation |")
        w("|---|---|---|---|---|")
        for r in flags:
            ev = r.get("explanation") if r.get("confirmed") else r.get("dismissed_reason")
            q = ("\"%s\" (%s). " % (r["quote"], r.get("location"))) if r.get("quote") else ""
            w("| %s | %s | %s | %s | %s%s |" % (r["id"], esc(rfs[r["id"]]["title"]), rfs[r["id"]]["severity"], "YES" if r["confirmed"] else "dismissed", esc(q), esc(ev)))
    w("")

    if recalc:
        w("## %s" % t["fin"])
        w("")
        w("Period: %s; first flow at t0: %s; discount rate per period: %s; annual equivalent: %s" % (
            recalc.get("period"), recalc.get("first_flow_at_t0"), fmt(recalc.get("discount_rate_per_period"), 6), fmt(recalc.get("annual_equivalent_rate"), 6)))
        w("")
        if recalc.get("comparisons"):
            w("| Metric | Claimed | Recomputed | Within tolerance |")
            w("|---|---|---|---|")
            for x in recalc["comparisons"]:
                w("| %s | %s | %s | %s |" % (x["metric"], fmt(x["claimed"]), fmt(x["recomputed"]), "yes" if x["within_tolerance"] else "**NO**"))
            w("")
        for k in ("npv", "payback_periods", "break_even_units", "dscr_min"):
            if recalc.get(k) is not None:
                w("- Recomputed %s: %s" % (k, fmt(recalc[k])))
        if recalc.get("irr_roots_annual_effective"):
            w("- IRR roots (annual effective): %s; unique: %s" % (", ".join(fmt(x) for x in recalc["irr_roots_annual_effective"]), recalc.get("irr_unique")))
        if recalc.get("reconciliation"):
            w("- Reconciliation tests run: %s" % ", ".join(recalc["reconciliation"].keys()))
        for f in recalc.get("flags", []):
            w("- **FLAG %s:** %s" % (f["code"], esc(f["detail"])))
        for x in recalc.get("warnings", []):
            w("- Warning: %s" % esc(x))
        w("")

    spots = F.get("number_spot_check", [])
    w("## %s" % t["spot"])
    w("")
    if spots:
        w("Supported: %s%% of %d sampled numbers; decision-critical numbers unsupported: %d" % (R["spot_check"]["supported_percent"], R["spot_check"]["n"], R["spot_check"]["decision_critical_unsupported"]))
        w("")
        w("| Value | %s | Claimed label | Verdict | Decision-critical | Note |" % t["where"])
        w("|---|---|---|---|---|---|")
        for s in spots:
            w("| %s | %s | %s | %s | %s | %s |" % (esc(s["value"]), s["location"], s["claimed_label"], s["verdict"], "yes" if s["decision_critical"] else "no", esc(s.get("note", ""))))
    else:
        w(t["none"])
    w("")

    sv = F.get("source_verification", [])
    w("## %s" % t["src"])
    w("")
    if sv:
        w("| Source | Method | Result | Decision-critical | Note |")
        w("|---|---|---|---|---|")
        for s in sv:
            w("| %s | %s | %s | %s | %s |" % (esc(s["source"]), s.get("method", ""), s["result"], "yes" if s["decision_critical"] else "no", esc(s.get("note", ""))))
    else:
        w(t["none"])
    w("")

    w("## %s" % t["findings"])
    w("")
    w("| ID | %s | %s | %s | %s | %s |" % (t["check"], t["severity"], t["status"], t["where"], t["gap"]))
    w("|---|---|---|---|---|---|")
    for g in sorted(R["groups"]):
        for cid, c in checks.items():
            if c["group"] != g or cid not in fm or cid in R["excluded_checks"]:
                continue
            f = fm[cid]
            locs = ", ".join(e["location"] for e in f.get("evidence", [])) or "-"
            note = f.get("gap") or f.get("na_reason") or ("Not provided: " + f.get("missing_artifact", "")) if f["status"] != "pass" else (f.get("note") or "")
            w("| %s | %s | %s | %s | %s | %s |" % (cid, esc(c["title"]), c["severity"], STATUS_ICON[f["status"]], locs, esc(note)))
    w("")

    w("## %s" % t["plan"])
    w("")
    for p in (1, 2, 3):
        items = [x for x in R["priority_actions"] if x["priority"] == p]
        if not items:
            continue
        w("**%s**" % PRIO[p])
        w("")
        for x in items:
            w("- **%s** %s: %s *(standard: %s)*" % (x["id"], x["title"], x["fix"], x["standard_reference"]))
        w("")
    w("After corrections, re-run the audit on the revised document: the score is only valid for the exact version audited (sha256 %s...)." % R["document_sha256"][:12])
    w("")

    w("## %s" % t["limits"])
    w("")
    w("- " + t["disclaimer"])
    w("- " + t["method"])
    w("- Checklist derived from the standard's SKILL.md only; its reference files were not available when the checklist was written.")
    if R["excluded_checks"]:
        w("- Checks excluded by tier/profile: %d." % len(R["excluded_checks"]))
    if R["counts"]["not_assessable"]:
        w("- %d check(s) could not be assessed because material was not provided: %s." % (R["counts"]["not_assessable"], ", ".join(sorted({fm[k]["missing_artifact"] for k in fm if fm[k]["status"] == "not_assessable"}))))
    if meta.get("files_not_provided"):
        w("- Files referenced but not provided: %s." % ", ".join(meta["files_not_provided"]))
    for x in (ext or {}).get("warnings", []) + meta.get("extraction_warnings", []):
        w("- Extraction warning: %s" % x)
    if meta.get("spot_check_shortfall_reason"):
        w("- Spot-check shortfall: %s" % meta["spot_check_shortfall_reason"])
    if meta.get("source_verification_shortfall_reason"):
        w("- Source verification shortfall: %s" % meta["source_verification_shortfall_reason"])
    for x in R.get("warnings", []):
        w("- Scoring warning: %s" % x)
    w("")

    w("## %s" % t["evidence"])
    w("")
    for cid, f in sorted(fm.items(), key=lambda kv: (checks[kv[0]]["group"], int("".join(ch for ch in kv[0] if ch.isdigit())))):
        if cid in R["excluded_checks"] or not f.get("evidence"):
            continue
        w("**%s** %s: %s" % (cid, checks[cid]["title"], STATUS_ICON[f["status"]]))
        for e in f["evidence"]:
            w("- %s: \"%s\"%s" % (e["location"], esc(e["quote"]), (" (" + esc(e["note"]) + ")") if e.get("note") else ""))
        w("")

    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")
    print("Report written:", a.out)
    if a.docx:
        if shutil.which("pandoc"):
            out_docx = os.path.splitext(a.out)[0] + ".docx"
            subprocess.run(["pandoc", a.out, "-o", out_docx], check=True)
            print("Word report written:", out_docx)
        else:
            print("pandoc not installed: open the .md in Word/Typora or install pandoc, then run: pandoc %s -o report.docx" % a.out)


if __name__ == "__main__":
    main()
