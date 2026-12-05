#!/usr/bin/env python3
"""
score_audit.py - validates the auditor's findings and COMPUTES the score and verdict.

The model judges each check; this script refuses incomplete or unsupported judgments and does
the arithmetic, so two auditors with the same findings always get the same verdict.

Guards enforced (errors stop the run, nothing is scored until they are fixed):
  * every check required for the assessed tier/profile has exactly one finding;
  * pass/partial need verbatim evidence; every quote is verified against document.txt AND must
    sit within +/-2 lines of the cited location;
  * fail with no evidence must list what was searched for;
  * not_applicable / not_assessable only where the checklist allows them, with a reason;
  * B3 status must agree with the number spot-check table (computed here);
  * F10 / F12 / F13 cannot be pass when the recalculation (financial_recalc.py) found a problem,
    and F12 / F13 cannot be pass without the recalculation having been run;
  * recalculation flags and unverifiable decision-critical sources force the matching red flags;
  * a confirmed red flag cannot sit on checks that are all marked pass.

Usage:
    python3 score_audit.py findings.json --document document.txt [--recalc recalc_result.json]
                           [--signals signals.json] [--out audit_result.json]
Exit codes: 0 ok, 1 validation errors, 2 usage/IO error.
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOC_RE = re.compile(r"^L(\d+)(?:-(\d+))?$")
STATUSES = ("pass", "partial", "fail", "not_applicable", "not_assessable")
SPOT_VERDICTS = ("supported", "mislabeled", "unsupported", "not_labeled")
SRC_RESULTS = ("confirmed", "mismatch", "not_found", "unreachable", "not_attempted")
LABELS = ("user_input", "primary_source", "secondary_source", "benchmark", "assumption", "calculated", "none")
TIERS = ("screen", "standard", "full")
DOC_TYPES = ("feasibility_study", "business_plan")


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2013", "-").replace("\u2014", "-")
    s = re.sub(r"[*_`|#]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


class Doc:
    def __init__(self, text):
        self.lines = text.splitlines()
        self.n = [norm(x) for x in self.lines]
        self.full = norm(text)

    def window(self, a, b, pad=2):
        lo, hi = max(1, a - pad), min(len(self.lines), b + pad)
        return " ".join(self.n[lo - 1:hi])

    def locate(self, frag):
        f = norm(frag)
        if not f:
            return []
        hits = []
        for i in range(len(self.n)):
            if f in " ".join(self.n[i:i + 4]) and f not in " ".join(self.n[i + 1:i + 5]):
                hits.append(i + 1)
            if len(hits) >= 5:
                break
        return hits


def split_fragments(q):
    return [x.strip() for x in re.split(r"\u2026|\.\.\.", q) if x.strip()]


def parse_loc(loc, doc, errs, where):
    m = LOC_RE.match(str(loc).strip())
    if not m:
        errs.append("%s: location '%s' must look like L120 or L120-128 (line numbers of document.txt)." % (where, loc))
        return None
    a = int(m.group(1))
    b = int(m.group(2) or a)
    if a < 1 or b < a or b > len(doc.lines):
        errs.append("%s: location '%s' is outside document.txt (1-%d)." % (where, loc, len(doc.lines)))
        return None
    if b - a > 60:
        errs.append("%s: location span %s is longer than 60 lines; cite the specific lines." % (where, loc))
        return None
    return a, b


def verify_quote(quote, loc, doc, errs, where, min_frag=12):
    rng = parse_loc(loc, doc, errs, where)
    if not quote or not str(quote).strip():
        errs.append("%s: empty quote." % where)
        return
    if len(quote) > 500:
        errs.append("%s: quote longer than 500 characters; quote only the decisive words." % where)
    frags = split_fragments(quote)
    for fr in frags:
        if len(norm(fr)) < min_frag:
            errs.append("%s: quote fragment '%s' is shorter than %d characters; quote enough to be unambiguous." % (where, fr, min_frag))
            continue
        if norm(fr) not in doc.full:
            errs.append("%s: quote not found in document.txt: '%s'" % (where, fr[:90]))
            continue
        if rng:
            if norm(fr) not in doc.window(rng[0], rng[1]):
                found = doc.locate(fr)
                errs.append("%s: quote exists but not at %s (found near line(s) %s). Fix the location." % (where, loc, ", ".join("L%d" % x for x in found) or "?"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("findings")
    ap.add_argument("--document", required=True)
    ap.add_argument("--checks", default=os.path.join(ROOT, "references", "checks.json"))
    ap.add_argument("--recalc", default=None)
    ap.add_argument("--signals", default=None)
    ap.add_argument("--out", default="audit_result.json")
    a = ap.parse_args()

    try:
        C = json.load(open(a.checks, encoding="utf-8"))
        F = json.load(open(a.findings, encoding="utf-8"))
        doc_text = open(a.document, encoding="utf-8").read()
        recalc = json.load(open(a.recalc, encoding="utf-8")) if a.recalc else None
        signals = json.load(open(a.signals, encoding="utf-8")) if a.signals else None
    except Exception as e:
        print("ERROR reading inputs:", e)
        sys.exit(2)

    doc = Doc(doc_text)
    errs, warns = [], []
    meta = F.get("meta", {})
    checks = {c["id"]: c for c in C["checks"]}
    rfs = {r["id"]: r for r in C["red_flags"]}

    # ---- meta
    for k in ("document", "doc_type", "tier_assessed", "audit_date"):
        if not meta.get(k):
            errs.append("meta.%s is required." % k)
    if meta.get("doc_type") not in DOC_TYPES:
        errs.append("meta.doc_type must be one of %s." % (DOC_TYPES,))
    if meta.get("tier_assessed") not in TIERS:
        errs.append("meta.tier_assessed must be one of %s." % (TIERS,))
    tc = meta.get("tier_claimed")
    if tc not in (None, "none") + TIERS:
        errs.append("meta.tier_claimed must be screen/standard/full/none.")
    doc_hash = hashlib.sha256(doc_text.encode("utf-8")).hexdigest()
    if meta.get("document_sha256") and meta["document_sha256"] != doc_hash:
        errs.append("meta.document_sha256 does not match --document: the findings were written against a different extraction.")
    if errs and (meta.get("tier_assessed") not in TIERS or meta.get("doc_type") not in DOC_TYPES):
        print("\n".join("ERROR: " + e for e in errs))
        sys.exit(1)

    tier, dtype = meta["tier_assessed"], meta["doc_type"]

    # ---- which checks are required
    required, excluded = {}, {}
    for cid, c in checks.items():
        if tier not in c["tiers"]:
            excluded[cid] = "tier"
        elif dtype == "business_plan" and c["bp"] == "not_required":
            excluded[cid] = "profile"
        else:
            required[cid] = c

    seen = {}
    for f in F.get("checks", []):
        cid = f.get("id")
        if cid not in checks:
            errs.append("Unknown check id '%s'." % cid)
            continue
        if cid in seen:
            errs.append("%s: duplicate finding." % cid)
        seen[cid] = f
    for cid in required:
        if cid not in seen:
            errs.append("%s: missing finding (required for tier '%s'): %s" % (cid, tier, required[cid]["title"]))
    for cid in seen:
        if cid in excluded:
            warns.append("%s: finding provided but check is excluded (%s); ignored in scoring." % (cid, excluded[cid]))

    # ---- per-finding validation
    for cid, f in seen.items():
        if cid not in required:
            continue
        c = checks[cid]
        st = f.get("status")
        ev = f.get("evidence") or []
        gap = (f.get("gap") or "").strip()
        if st not in STATUSES:
            errs.append("%s: status must be one of %s (got %r)." % (cid, STATUSES, st))
            continue
        for i, e in enumerate(ev):
            if not isinstance(e, dict) or "location" not in e or "quote" not in e:
                errs.append("%s: evidence[%d] needs 'location' and 'quote'." % (cid, i))
                continue
            verify_quote(e["quote"], e["location"], doc, errs, "%s evidence[%d]" % (cid, i))
        if st == "pass":
            if not ev and c.get("negative_check"):
                # a 'nothing wrong found' check: pass is allowed without quotes only after a documented full-text search
                if len(f.get("searched_for") or []) < 3:
                    errs.append("%s: 'pass' on a negative check (absence of a defect) needs 'searched_for' (>=3 terms you scanned the whole document for) or quoted benign contexts." % cid)
                if signals and signals.get("per_check", {}).get(cid, {}).get("hint") == "concern_hits_found":
                    errs.append("%s: precheck found possible defect text (lines %s). A 'pass' needs evidence quoting those lines and why they are benign." % (cid, signals["per_check"][cid].get("first_lines")))
            elif not ev:
                errs.append("%s: 'pass' needs at least one verbatim evidence item." % cid)
            if gap:
                errs.append("%s: 'pass' must not carry a gap; if a gap exists the status is 'partial'." % cid)
        elif st == "partial":
            if not ev:
                errs.append("%s: 'partial' needs evidence of what IS present." % cid)
            if len(gap) < 20:
                errs.append("%s: 'partial' needs a gap statement (>=20 chars) saying what is missing." % cid)
        elif st == "fail":
            if len(gap) < 20:
                errs.append("%s: 'fail' needs a gap statement (>=20 chars)." % cid)
            if not ev:
                sf = f.get("searched_for") or []
                if len(sf) < 2:
                    errs.append("%s: 'fail' without evidence needs 'searched_for' (>=2 terms/sections you looked for and did not find)." % cid)
        elif st == "not_applicable":
            if not c.get("conditional"):
                errs.append("%s: not_applicable is not allowed for this check (%s)." % (cid, "it has no conditional clause"))
            if len((f.get("na_reason") or "").strip()) < 15:
                errs.append("%s: not_applicable needs 'na_reason' (>=15 chars) tied to the document." % cid)
        elif st == "not_assessable":
            if not c.get("artifact_dependent"):
                errs.append("%s: not_assessable is only allowed for model/artifact-dependent checks." % cid)
            if not (f.get("missing_artifact") or "").strip():
                errs.append("%s: not_assessable needs 'missing_artifact' (name the file not provided)." % cid)
            if not ev:
                errs.append("%s: not_assessable needs evidence quoting where the document refers to the missing artifact." % cid)
        if signals and st == "fail" and not ev:
            h = signals.get("per_check", {}).get(cid, {})
            if h.get("hint") in ("all_found",):
                warns.append("%s: marked fail with no evidence although precheck found all its signals (lines %s). Re-read before confirming." % (cid, h.get("first_lines")))

    # ---- B3 vs spot-check
    spots = F.get("number_spot_check", [])
    need = C["meta"]["spot_check_minimum"][tier]
    if len(spots) < need and not meta.get("spot_check_shortfall_reason"):
        errs.append("number_spot_check has %d entries; at least %d are required for tier '%s' (or set meta.spot_check_shortfall_reason)." % (len(spots), need, tier))
    sup = 0
    dc_bad = 0
    for i, s in enumerate(spots):
        w = "number_spot_check[%d]" % i
        if s.get("claimed_label") not in LABELS:
            errs.append("%s: claimed_label must be one of %s." % (w, LABELS))
        if s.get("verdict") not in SPOT_VERDICTS:
            errs.append("%s: verdict must be one of %s." % (w, SPOT_VERDICTS))
        if not isinstance(s.get("decision_critical"), bool):
            errs.append("%s: decision_critical must be true/false." % w)
        if not s.get("value"):
            errs.append("%s: value (the number as printed) is required." % w)
        else:
            verify_quote(s["value"], s.get("location", ""), doc, errs, w, min_frag=2)
        if s.get("verdict") == "supported":
            sup += 1
        elif s.get("decision_critical") is True:
            dc_bad += 1
    spot_pct = (100.0 * sup / len(spots)) if spots else None
    if "B3" in required and "B3" in seen and spots and seen["B3"].get("status") in STATUSES:
        exp = "pass" if (spot_pct >= 90 and dc_bad == 0) else "partial" if (spot_pct >= 70 and dc_bad == 0) else "fail"
        if seen["B3"]["status"] in ("pass", "partial", "fail") and seen["B3"]["status"] != exp:
            errs.append("B3: status '%s' disagrees with the spot-check table (%.0f%% supported, %d decision-critical unsupported => '%s')." % (seen["B3"]["status"], spot_pct, dc_bad, exp))
    if "B3" in required and not spots and seen.get("B3", {}).get("status") in ("pass", "partial"):
        errs.append("B3: cannot be pass/partial without number_spot_check entries.")

    # ---- source verification
    sv = F.get("source_verification", [])
    if len(sv) < 3 and not meta.get("source_verification_shortfall_reason"):
        errs.append("source_verification needs >=3 entries (decision-critical sources) or meta.source_verification_shortfall_reason.")
    sv_bad_dc = False
    for i, s in enumerate(sv):
        w = "source_verification[%d]" % i
        if s.get("result") not in SRC_RESULTS:
            errs.append("%s: result must be one of %s." % (w, SRC_RESULTS))
        if not isinstance(s.get("decision_critical"), bool):
            errs.append("%s: decision_critical must be true/false." % w)
        if not s.get("source"):
            errs.append("%s: source is required." % w)
        if s.get("result") in ("mismatch", "not_found") and s.get("decision_critical") is True:
            sv_bad_dc = True

    # ---- red flags
    logged = {}
    for i, r in enumerate(F.get("red_flags", [])):
        w = "red_flags[%d]" % i
        rid = r.get("id")
        if rid not in rfs:
            errs.append("%s: unknown red flag id '%s'." % (w, rid))
            continue
        if rid in logged:
            errs.append("%s: duplicate red flag %s." % (w, rid))
        logged[rid] = r
        if not isinstance(r.get("confirmed"), bool):
            errs.append("%s: confirmed must be true/false." % w)
            continue
        if r["confirmed"]:
            if len((r.get("explanation") or "").strip()) < 30:
                errs.append("%s: confirmed red flag needs an explanation (>=30 chars)." % w)
            if r.get("quote"):
                verify_quote(r["quote"], r.get("location", ""), doc, errs, w)
            elif not r.get("source_artifact"):
                errs.append("%s: confirmed red flag needs a verbatim 'quote'+'location' or a 'source_artifact' (e.g. recalc_result.json)." % w)
            linked = rfs[rid]["linked_checks"]
            sts = [seen[l]["status"] for l in linked if l in seen and l in required]
            if sts and all(s == "pass" for s in sts):
                errs.append("%s: %s is confirmed but all its linked checks (%s) are marked pass; at least one must be partial/fail." % (w, rid, ", ".join(linked)))
        else:
            if len((r.get("dismissed_reason") or "").strip()) < 40:
                errs.append("%s: a dismissed red flag needs dismissed_reason (>=40 chars)." % w)

    # ---- recalculation coupling
    recalc_summary = None
    if recalc is not None:
        recalc_summary = {"flags": recalc.get("flags", []), "comparisons": recalc.get("comparisons", []),
                          "reconciliation_tests": list(recalc.get("reconciliation", {}).keys()),
                          "red_flags_implied": recalc.get("red_flags_implied", [])}
        for rid in recalc.get("red_flags_implied", []):
            if rid not in logged:
                errs.append("recalculation implies %s (%s) but it is not in red_flags. Log it (confirmed:true with source_artifact) or dismiss it with a reason after correcting the recalc input." % (rid, rfs[rid]["title"]))
            elif not logged[rid].get("confirmed"):
                warns.append("%s is implied by the recalculation but was dismissed: make sure the recalc input was wrong, then re-run it." % rid)
        codes = {f["code"] for f in recalc.get("flags", [])}
        if recalc.get("any_comparison_outside_tolerance") and seen.get("F13", {}).get("status") in ("pass", "partial"):
            errs.append("F13: cannot be pass/partial: the recalculation found a metric outside tolerance. Mark fail.")
        if "RATE_BASIS_MISMATCH" in codes and seen.get("F10", {}).get("status") in ("pass", "partial"):
            errs.append("F10: cannot be pass/partial: the recalculation shows a discount-rate basis mismatch. Mark fail.")
        if codes & {"SOURCES_USES_UNBALANCED", "CASH_ROLLFORWARD_BREAK", "BALANCE_SHEET_UNBALANCED"}:
            if seen.get("F12", {}).get("status") in ("pass", "partial"):
                errs.append("F12: cannot be pass/partial: the reconciliation tests found a break. Mark fail.")
        if "SOURCES_USES_UNBALANCED" in codes and seen.get("F4", {}).get("status") in ("pass", "partial"):
            errs.append("F4: cannot be pass/partial: sources do not equal uses. Mark fail.")
        if "TERMINAL_VALUE_DRIVES_NPV" in codes and seen.get("F16", {}).get("status") == "pass":
            errs.append("F16: cannot be pass: NPV is positive only because of terminal value.")
        if codes & {"NEGATIVE_CASH", "DSCR_BELOW_ONE", "MULTIPLE_SIGN_CHANGES"} and seen.get("F15", {}).get("status") == "pass":
            warns.append("F15 is pass but the recalculation shows %s: confirm the document flags/handles each." % ", ".join(sorted(codes & {"NEGATIVE_CASH", "DSCR_BELOW_ONE", "MULTIPLE_SIGN_CHANGES"})))
        if "MULTIPLE_SIGN_CHANGES" in codes and seen.get("F11", {}).get("status") == "pass":
            warns.append("F11 is pass but cash flows change sign more than once: confirm the document explains IRR non-uniqueness.")
    else:
        for cid in ("F13",):
            if seen.get(cid, {}).get("status") in ("pass", "partial") and cid in required:
                errs.append("%s: pass/partial requires the independent recalculation: run financial_recalc.py and pass --recalc." % cid)
        if seen.get("F12", {}).get("status") in ("pass", "partial") and "F12" in required:
            errs.append("F12: pass/partial requires reconciliation tests: run financial_recalc.py (sources_uses / cash_rollforward / balance_sheet) and pass --recalc.")
    if recalc is not None and "F12" in required and seen.get("F12", {}).get("status") == "pass":
        if len(recalc.get("reconciliation", {})) < 2:
            errs.append("F12: pass requires at least 2 reconciliation tests in the recalculation (sources_uses, cash_rollforward, balance_sheet); found %d." % len(recalc.get("reconciliation", {})))
    if sv_bad_dc and "RF-14" not in logged:
        errs.append("A decision-critical source was verified as mismatch/not_found: log RF-14 in red_flags.")
    if sv_bad_dc and seen.get("B4", {}).get("status") == "pass":
        errs.append("B4: cannot be pass: a decision-critical source could not be confirmed.")

    # ---- linked red-flag hints (one aggregated line, not one per check)
    hint = {}
    for cid, f in seen.items():
        if cid in required and f.get("status") == "fail":
            for rid in checks[cid]["linked_red_flags"]:
                if rid not in logged:
                    hint.setdefault(rid, []).append(cid)
    if hint:
        warns.append("Red flags not logged that may apply (decide for each, log or ignore): " + "; ".join("%s <- %s" % (r, ",".join(v)) for r, v in sorted(hint.items())))

    if errs:
        print("VALIDATION FAILED: %d error(s)" % len(errs))
        for e in errs:
            print("  ERROR:", e)
        for w in warns:
            print("  WARN:", w)
        sys.exit(1)

    # ---- scoring
    pts = C["meta"]["status_points"]
    tot_req_w = sum(c["weight"] for c in required.values())
    na_w = sum(c["weight"] for cid, c in required.items() if seen[cid]["status"] == "not_applicable")
    nass_w = sum(c["weight"] for cid, c in required.items() if seen[cid]["status"] == "not_assessable")
    base_w = tot_req_w - na_w
    assessed_w = base_w - nass_w
    earned = sum(c["weight"] * pts.get(seen[cid]["status"], 0) for cid, c in required.items() if seen[cid]["status"] in pts)
    score = round(100.0 * earned / assessed_w, 1) if assessed_w else 0.0
    coverage = round(100.0 * assessed_w / base_w, 1) if base_w else 0.0

    counts = {s: 0 for s in STATUSES}
    for cid in required:
        counts[seen[cid]["status"]] += 1
    crit = [cid for cid, c in required.items() if c["severity"] == "critical"]
    crit_fail = [cid for cid in crit if seen[cid]["status"] == "fail"]
    crit_partial = [cid for cid in crit if seen[cid]["status"] == "partial"]
    crit_nass = [cid for cid in crit if seen[cid]["status"] == "not_assessable"]
    conf = [rid for rid, r in logged.items() if r["confirmed"]]
    conf_blocker = [rid for rid in conf if rfs[rid]["severity"] == "blocker"]
    conf_major = [rid for rid in conf if rfs[rid]["severity"] == "major"]

    reasons = []
    if coverage < C["meta"]["verdict_rules"]["inconclusive_if_coverage_below"]:
        verdict = "Inconclusive"
        reasons.append("assessable coverage %.1f%% < 60%%" % coverage)
    elif conf_blocker:
        verdict = "Does not conform"
        reasons.append("confirmed blocker red flag(s): %s" % ", ".join(conf_blocker))
    elif len(crit_fail) >= 3 or score < 50:
        verdict = "Does not conform"
        if len(crit_fail) >= 3:
            reasons.append("%d critical checks failed (%s)" % (len(crit_fail), ", ".join(crit_fail)))
        if score < 50:
            reasons.append("score %.1f < 50" % score)
    elif crit_fail or score < 70 or conf_major:
        verdict = "Partially conforms"
        if crit_fail:
            reasons.append("critical check(s) failed: %s" % ", ".join(crit_fail))
        if score < 70:
            reasons.append("score %.1f < 70" % score)
        if conf_major:
            reasons.append("confirmed major red flag(s): %s" % ", ".join(conf_major))
    elif score >= 85 and len(crit_partial) <= 1 and not crit_nass and coverage >= 80 and not conf:
        verdict = "Conforms"
        reasons.append("score %.1f >= 85, <=1 critical partial, no critical check unassessed, coverage %.1f%%, no confirmed red flag" % (score, coverage))
    else:
        verdict = "Conforms with gaps"
        why = []
        if score < 85:
            why.append("score %.1f < 85" % score)
        if len(crit_partial) > 1:
            why.append("%d critical partials (%s)" % (len(crit_partial), ", ".join(crit_partial)))
        if crit_nass:
            why.append("critical check(s) not assessable: %s" % ", ".join(crit_nass))
        if coverage < 80:
            why.append("coverage %.1f%% < 80%%" % coverage)
        reasons.append("; ".join(why) or "does not meet every condition for 'Conforms'")

    # group scores
    groups = {}
    for cid, c in required.items():
        g = groups.setdefault(c["group"], {"name": c["group_name"], "weight": 0, "earned": 0.0, "n": 0, "pass": 0, "partial": 0, "fail": 0, "excluded": 0})
        st = seen[cid]["status"]
        g["n"] += 1
        if st in pts:
            g["weight"] += c["weight"]
            g["earned"] += c["weight"] * pts[st]
            g[st] += 1
        else:
            g["excluded"] += 1
    for g in groups.values():
        g["score"] = round(100.0 * g["earned"] / g["weight"], 1) if g["weight"] else None
        del g["earned"]

    # priority list
    def prio(cid):
        c = checks[cid]
        st = seen[cid]["status"]
        if (c["severity"] == "critical" and st == "fail") or any(rfs[r]["severity"] == "blocker" and cid in rfs[r]["linked_checks"] for r in conf):
            return 1
        if (c["severity"] == "critical" and st == "partial") or (c["severity"] == "major" and st == "fail"):
            return 2
        return 3
    actions = []
    for cid, c in required.items():
        st = seen[cid]["status"]
        if st in ("fail", "partial", "not_assessable"):
            actions.append({"priority": prio(cid) if st != "not_assessable" else 2, "id": cid, "title": c["title"], "severity": c["severity"],
                            "status": st, "gap": seen[cid].get("gap") or ("Artifact not provided: " + seen[cid].get("missing_artifact", "")),
                            "fix": c["fix"], "standard_reference": c["source"]})
    actions.sort(key=lambda x: (x["priority"], -checks[x["id"]]["weight"], 0 if x["status"] == "fail" else 1, x["id"]))

    result = {
        "audited_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "checklist_version": C["meta"]["checklist_version"],
        "standard_sha256": C["meta"]["derived_from_sha256"],
        "document": meta["document"], "doc_type": dtype, "tier_assessed": tier, "tier_claimed": tc or "none",
        "document_sha256": doc_hash,
        "verdict": verdict, "verdict_reasons": reasons, "score": score, "coverage_percent": coverage,
        "counts": counts, "required_checks": len(required), "excluded_checks": excluded,
        "critical": {"fail": crit_fail, "partial": crit_partial, "not_assessable": crit_nass},
        "red_flags_confirmed": conf, "red_flags_dismissed": [r for r, v in logged.items() if not v["confirmed"]],
        "groups": groups,
        "spot_check": {"n": len(spots), "supported_percent": None if spot_pct is None else round(spot_pct, 1), "decision_critical_unsupported": dc_bad},
        "source_verification": {"n": len(sv), "by_result": {k: sum(1 for s in sv if s.get("result") == k) for k in SRC_RESULTS}},
        "recalculation": recalc_summary,
        "priority_actions": actions,
        "warnings": warns,
    }
    json.dump(result, open(a.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("VALID. Verdict: %s | score %.1f | coverage %.1f%% | pass %d partial %d fail %d n/a %d not-assessable %d" % (
        verdict, score, coverage, counts["pass"], counts["partial"], counts["fail"], counts["not_applicable"], counts["not_assessable"]))
    for r in reasons:
        print("  reason:", r)
    for w in warns:
        print("  WARN:", w)
    print("Written:", a.out)


if __name__ == "__main__":
    main()
