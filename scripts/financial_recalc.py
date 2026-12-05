#!/usr/bin/env python3
"""
financial_recalc.py - independent recalculation of a study's headline metrics.

Input : a JSON file (see assets/recalc-input-template.json) that the auditor fills from the
        document's own tables. Nothing is invented: only numbers printed in the document.
Output: recalc_result.json with recomputed NPV / IRR (all roots) / MIRR / payback / break-even /
        DSCR, comparison with the CLAIMED values, a diagnosis of the discount-rate basis and
        timing convention, reconciliation tests (sources & uses, cash roll-forward, balance
        sheet) and a list of FLAGS that score_audit.py reads.

Usage:
    python3 financial_recalc.py input.json [--out recalc_result.json]

Conventions (stated, never silent):
  * Tolerances are RELATIVE by default (NPV 1%, IRR 0.1 pp, payback 0.1 period, tie-outs 0.1%).
    Set tolerance.npv_absolute / tie_absolute to half the last printed digit when the document rounds
    (e.g. 0.05 for figures printed with one decimal) so rounding is never reported as an error.
  * cash_flows[0] is period 0 and is NOT discounted when first_flow_at_t0 is true (default).
    If first_flow_at_t0 is false, the first flow is discounted one full period (Excel NPV() convention).
  * discount_rate_basis: effective_annual | nominal_annual | effective_per_period
      effective_annual   -> r_p = (1+r)^(1/m) - 1
      nominal_annual     -> r_p = r / m
      effective_per_period -> r_p = r
    m = periods per year (monthly 12, quarterly 4, annual 1)
"""
import argparse
import json
import math
import sys

PPY = {"monthly": 12, "quarterly": 4, "annual": 1}
DEFAULT_TOL = {"npv_relative": 0.01, "npv_absolute": 0.0, "irr_percentage_point": 0.001, "payback_periods": 0.1,
               "mirr_percentage_point": 0.001, "dscr_absolute": 0.05, "tie_relative": 0.001, "tie_absolute": 0.0}


def rate_per_period(rate, basis, m):
    if basis == "effective_annual":
        return (1 + rate) ** (1.0 / m) - 1
    if basis == "nominal_annual":
        return rate / m
    if basis == "effective_per_period":
        return rate
    raise ValueError("discount_rate_basis must be effective_annual, nominal_annual or effective_per_period")


def npv(cfs, r, t0=True):
    shift = 0 if t0 else 1
    return sum(cf / (1 + r) ** (i + shift) for i, cf in enumerate(cfs))


def sign_changes(cfs):
    s = [1 if x > 0 else -1 for x in cfs if abs(x) > 1e-12]
    return sum(1 for a, b in zip(s, s[1:]) if a != b)


def irr_roots(cfs):
    """All real roots of NPV(r)=0 for r in (-0.99, 100] found by scan + bisection (per-period)."""
    if not (any(x > 0 for x in cfs) and any(x < 0 for x in cfs)):
        return []
    grid = [-0.99 + i * 0.001 for i in range(0, 1500)] + [0.5 + i * 0.05 for i in range(0, 1990)]
    grid = sorted(set(round(g, 6) for g in grid))
    vals = [npv(cfs, g) for g in grid]
    roots = []
    for (a, fa), (b, fb) in zip(zip(grid, vals), zip(grid[1:], vals[1:])):
        if fa == 0:
            roots.append(a)
        elif fa * fb < 0:
            lo, hi = a, b
            for _ in range(200):
                mid = (lo + hi) / 2
                fm = npv(cfs, mid)
                if fa * fm <= 0:
                    hi = mid
                else:
                    lo, fa = mid, fm
            roots.append((lo + hi) / 2)
    out = []
    for r in roots:
        if not out or abs(r - out[-1]) > 1e-7:
            out.append(r)
    return out


def annualise(r_p, m):
    return (1 + r_p) ** m - 1


def mirr(cfs, finance_rate_p, reinvest_rate_p):
    n = len(cfs) - 1
    pv_neg = sum(cf / (1 + finance_rate_p) ** i for i, cf in enumerate(cfs) if cf < 0)
    fv_pos = sum(cf * (1 + reinvest_rate_p) ** (n - i) for i, cf in enumerate(cfs) if cf > 0)
    if pv_neg == 0 or fv_pos <= 0 or n <= 0:
        return None
    return (fv_pos / -pv_neg) ** (1.0 / n) - 1


def payback(cfs, r=None):
    cum = 0.0
    for i, cf in enumerate(cfs):
        prev = cum
        cum += cf / ((1 + r) ** i) if r is not None else cf
        if i > 0 and prev < 0 <= cum:
            frac = (-prev) / (cum - prev) if cum != prev else 0
            return (i - 1) + frac
    return None


def close(a, b, rel, abs_):
    return abs(a - b) <= max(abs_, rel * max(abs(a), abs(b)), 1e-9)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("--out", default="recalc_result.json")
    a = ap.parse_args()
    d = json.load(open(a.input, encoding="utf-8"))

    tol = dict(DEFAULT_TOL)
    tol.update(d.get("tolerance", {}))
    period = d.get("period", "annual")
    m = PPY[period]
    t0 = d.get("first_flow_at_t0", True)
    claimed = d.get("claimed", {})
    flags, warnings, notes = [], [], []
    res = {"currency": d.get("currency"), "period": period, "periods_per_year": m, "first_flow_at_t0": t0,
           "tolerances": tol, "inputs_echo": {k: d.get(k) for k in ("discount_rate", "discount_rate_basis", "finance_rate", "reinvest_rate")},
           "comparisons": [], "reconciliation": {}, "flags": flags, "warnings": warnings, "notes": notes}

    def flag(code, detail):
        flags.append({"code": code, "detail": detail})

    cfs = d.get("cash_flows")
    if cfs:
        cfs = [float(x) for x in cfs]
        res["n_periods"] = len(cfs)
        res["sign_changes"] = sign_changes(cfs)
        basis = d.get("discount_rate_basis")
        rate = d.get("discount_rate")
        if rate is None or basis is None:
            warnings.append("discount_rate and discount_rate_basis are required for NPV; NPV not computed (and this is itself a finding for check F10).")
        else:
            r_p = rate_per_period(rate, basis, m)
            res["discount_rate_per_period"] = r_p
            res["annual_equivalent_rate"] = annualise(r_p, m)
            my_npv = npv(cfs, r_p, t0)
            res["npv"] = my_npv
            res["npv_undiscounted_sum"] = sum(cfs)
            # basis / convention diagnosis against the CLAIMED NPV
            if "npv" in claimed and claimed["npv"] is not None:
                cl = float(claimed["npv"])
                ok = close(my_npv, cl, tol["npv_relative"], tol["npv_absolute"])
                res["comparisons"].append({"metric": "npv", "claimed": cl, "recomputed": my_npv, "within_tolerance": ok})
                alts = {}
                for b in ("effective_annual", "nominal_annual", "effective_per_period"):
                    rp = rate_per_period(rate, b, m)
                    for conv in (True, False):
                        alts["%s|first_flow_at_t0=%s" % (b, conv)] = npv(cfs, rp, conv)
                matches = [k for k, v in alts.items() if close(v, cl, tol["npv_relative"], tol["npv_absolute"])]
                res["npv_diagnosis"] = {"alternatives": alts, "alternatives_matching_claimed": matches}
                declared = "%s|first_flow_at_t0=%s" % (basis, t0)
                if not ok:
                    if matches:
                        wrong_basis = [k for k in matches if k.split("|")[0] != basis]
                        wrong_conv = [k for k in matches if k.split("|")[0] == basis]
                        if wrong_basis and m > 1 and basis != "effective_per_period":
                            flag("RATE_BASIS_MISMATCH", "Claimed NPV %.2f matches a different rate basis (%s) than the declared '%s'; annual rate probably applied to %s flows without conversion." % (cl, ", ".join(wrong_basis), basis, period))
                        elif wrong_conv:
                            warnings.append("Claimed NPV matches the other timing convention (%s). Not an error if the document states that convention; otherwise a finding for F10/F13." % ", ".join(wrong_conv))
                            flag("NPV_MISMATCH", "Claimed NPV %.2f differs from recomputed %.2f under the declared convention (%s); it matches only the other timing convention." % (cl, my_npv, declared))
                        else:
                            flag("RATE_BASIS_MISMATCH", "Claimed NPV matches alternative basis %s." % ", ".join(matches))
                    else:
                        flag("NPV_MISMATCH", "Claimed NPV %.2f vs recomputed %.2f (declared %s); no alternative basis explains it." % (cl, my_npv, declared))
                elif d.get("discount_rate_basis") == "effective_per_period" and m > 1 and rate is not None and rate > 0.08 and period == "monthly":
                    warnings.append("A monthly per-period discount rate above 8%% (%.1f%%/month) is unusual; confirm it is not an annual rate." % (rate * 100))
            # IRR
            roots = irr_roots(cfs)
            res["irr_roots_per_period"] = roots
            res["irr_roots_annual_effective"] = [annualise(x, m) for x in roots]
            res["irr_roots_annual_nominal"] = [x * m for x in roots]
            res["irr_unique"] = (len(roots) == 1 and res["sign_changes"] == 1)
            if len(roots) == 0:
                warnings.append("No IRR exists (cash flows do not change sign or NPV never crosses zero). Rely on NPV/MIRR; any reported IRR is unsupported.")
            if res["sign_changes"] > 1:
                flag("MULTIPLE_SIGN_CHANGES", "Cash flows change sign %d times: IRR may be non-unique; roots found: %d. Check the document explains this (F11)." % (res["sign_changes"], len(roots)))
            if "irr" in claimed and claimed["irr"] is not None:
                cl = float(claimed["irr"])
                ib = d.get("claimed_irr_basis", "effective_annual")
                if not roots:
                    res["comparisons"].append({"metric": "irr", "claimed": cl, "recomputed": None, "within_tolerance": False})
                    flag("IRR_MISMATCH", "Claimed IRR %.4f but no IRR exists for these cash flows." % cl)
                else:
                    conv = {"effective_annual": lambda x: annualise(x, m), "nominal_annual": lambda x: x * m, "per_period": lambda x: x}[ib]
                    cands = [conv(x) for x in roots]
                    best = min(cands, key=lambda x: abs(x - cl))
                    ok = abs(best - cl) <= tol["irr_percentage_point"]
                    res["comparisons"].append({"metric": "irr (%s)" % ib, "claimed": cl, "recomputed": best, "all_roots": cands, "within_tolerance": ok})
                    if not ok:
                        other = {"effective_annual": [annualise(x, m) for x in roots], "nominal_annual": [x * m for x in roots], "per_period": roots}
                        explained = [k for k, v in other.items() if k != ib and any(abs(x - cl) <= tol["irr_percentage_point"] for x in v)]
                        if explained:
                            flag("IRR_MISMATCH", "Claimed IRR %.4f matches the %s IRR, not the declared %s basis (periodic IRR mixed with annual?)." % (cl, explained[0], ib))
                        else:
                            flag("IRR_MISMATCH", "Claimed IRR %.4f vs recomputed %.4f (%s)." % (cl, best, ib))
            # MIRR
            fr, rr = d.get("finance_rate"), d.get("reinvest_rate")
            if fr is not None and rr is not None:
                frp = rate_per_period(fr, basis or "effective_annual", m)
                rrp = rate_per_period(rr, basis or "effective_annual", m)
                mp = mirr(cfs, frp, rrp)
                res["mirr_per_period"] = mp
                res["mirr_annual_effective"] = None if mp is None else annualise(mp, m)
                if "mirr" in claimed and claimed["mirr"] is not None and mp is not None:
                    cl = float(claimed["mirr"])
                    ann = annualise(mp, m)
                    ok = abs(ann - cl) <= tol["mirr_percentage_point"]
                    res["comparisons"].append({"metric": "mirr (annual effective)", "claimed": cl, "recomputed": ann, "within_tolerance": ok})
                    if not ok:
                        flag("MIRR_MISMATCH", "Claimed MIRR %.4f vs recomputed %.4f." % (cl, ann))
            # payback
            pb = payback(cfs)
            dpb = payback(cfs, r_p) if rate is not None and basis else None
            res["payback_periods"] = pb
            res["payback_years"] = None if pb is None else pb / m
            res["discounted_payback_periods"] = dpb
            if "payback_periods" in claimed and claimed["payback_periods"] is not None:
                cl = float(claimed["payback_periods"])
                if pb is None:
                    res["comparisons"].append({"metric": "payback_periods", "claimed": cl, "recomputed": None, "within_tolerance": False})
                    flag("PAYBACK_MISMATCH", "Claimed payback %.2f periods but cumulative cash flow never turns positive in the horizon." % cl)
                else:
                    ok = abs(pb - cl) <= tol["payback_periods"]
                    res["comparisons"].append({"metric": "payback_periods", "claimed": cl, "recomputed": pb, "within_tolerance": ok})
                    if not ok:
                        flag("PAYBACK_MISMATCH", "Claimed payback %.2f vs recomputed %.2f periods." % (cl, pb))
            if "payback_years" in claimed and claimed["payback_years"] is not None:
                cl = float(claimed["payback_years"]) * m
                if pb is None:
                    flag("PAYBACK_MISMATCH", "Claimed payback of %.2f years but cumulative cash flow never turns positive." % claimed["payback_years"])
                    res["comparisons"].append({"metric": "payback_years", "claimed": claimed["payback_years"], "recomputed": None, "within_tolerance": False})
                else:
                    ok = abs(pb - cl) <= tol["payback_periods"] * max(1, m / 4)
                    res["comparisons"].append({"metric": "payback_years", "claimed": claimed["payback_years"], "recomputed": pb / m, "within_tolerance": ok})
                    if not ok:
                        flag("PAYBACK_MISMATCH", "Claimed payback %.2f years vs recomputed %.2f years." % (claimed["payback_years"], pb / m))
            # terminal-value share
            tv = d.get("terminal_value_in_last_flow")
            if tv is not None and rate is not None and basis:
                pv_tv = tv / (1 + r_p) ** (len(cfs) - 1 + (0 if t0 else 1))
                res["terminal_value_pv"] = pv_tv
                res["npv_without_terminal_value"] = my_npv - pv_tv
                if my_npv > 0 and my_npv - pv_tv <= 0:
                    flag("TERMINAL_VALUE_DRIVES_NPV", "NPV %.2f is positive only because of terminal value (PV %.2f); NPV without it is %.2f." % (my_npv, pv_tv, my_npv - pv_tv))
                elif my_npv != 0:
                    res["terminal_share_of_npv"] = pv_tv / my_npv if my_npv else None
            # negative cumulative cash
            cum, mn = 0.0, 0.0
            for cf in cfs:
                cum += cf
                mn = min(mn, cum)
            res["min_cumulative_cash_flow"] = mn
    else:
        warnings.append("No cash_flows supplied: NPV/IRR/MIRR/payback could not be recomputed (document may not publish period-by-period cash flows: that is itself a finding for F13).")

    # break-even
    ue = d.get("unit_economics")
    if ue:
        price, vc, fc = ue.get("price"), ue.get("variable_cost_per_unit"), ue.get("fixed_costs_per_period")
        if None not in (price, vc, fc):
            contrib = price - vc
            res["contribution_per_unit"] = contrib
            if contrib <= 0:
                res["break_even_units"] = None
                res["break_even_note"] = "Contribution per unit is %.4f (<= 0): break-even volume does not exist." % contrib
                if ue.get("claimed_break_even_units") is not None:
                    flag("BREAKEVEN_WITH_NONPOSITIVE_CONTRIBUTION", "A break-even of %s units is claimed but contribution per unit is <= 0." % ue["claimed_break_even_units"])
            else:
                be = fc / contrib
                res["break_even_units"] = be
                if ue.get("claimed_break_even_units") is not None:
                    cl = float(ue["claimed_break_even_units"])
                    ok = close(be, cl, 0.02, 1.0)
                    res["comparisons"].append({"metric": "break_even_units", "claimed": cl, "recomputed": be, "within_tolerance": ok})
                    if not ok:
                        flag("BREAKEVEN_MISMATCH", "Claimed break-even %.1f units vs recomputed %.1f." % (cl, be))
        else:
            warnings.append("unit_economics needs price, variable_cost_per_unit and fixed_costs_per_period.")

    # DSCR
    debt = d.get("debt")
    if debt and debt.get("cfads") and debt.get("debt_service"):
        ds = [(c, s) for c, s in zip(debt["cfads"], debt["debt_service"]) if s]
        if ds:
            ratios = [c / s for c, s in ds]
            res["dscr_min"] = min(ratios)
            res["dscr_avg"] = sum(ratios) / len(ratios)
            if res["dscr_min"] < 1.0:
                flag("DSCR_BELOW_ONE", "Minimum DSCR %.2f < 1.0: cash flow does not cover debt service in at least one period; check the document flags it (F15)." % res["dscr_min"])
            if claimed.get("dscr_min") is not None:
                ok = abs(res["dscr_min"] - float(claimed["dscr_min"])) <= tol["dscr_absolute"]
                res["comparisons"].append({"metric": "dscr_min", "claimed": claimed["dscr_min"], "recomputed": res["dscr_min"], "within_tolerance": ok})
                if not ok:
                    flag("DSCR_MISMATCH", "Claimed minimum DSCR %.2f vs recomputed %.2f." % (claimed["dscr_min"], res["dscr_min"]))

    # reconciliation
    rec = res["reconciliation"]
    su = d.get("sources_uses")
    if su:
        s_tot = sum(float(v) for v in su.get("sources", {}).values())
        u_tot = sum(float(v) for v in su.get("uses", {}).values())
        ok = close(s_tot, u_tot, tol["tie_relative"], tol["tie_absolute"])
        rec["sources_uses"] = {"sources_total": s_tot, "uses_total": u_tot, "difference": s_tot - u_tot, "balanced": ok}
        if not ok:
            flag("SOURCES_USES_UNBALANCED", "Sources %.2f vs uses %.2f (difference %.2f)." % (s_tot, u_tot, s_tot - u_tot))
    rf = d.get("cash_rollforward")
    if rf:
        breaks, negs = [], []
        for i, row in enumerate(rf):
            exp = float(row["opening"]) + float(row["net_flow"])
            if not close(exp, float(row["closing"]), tol["tie_relative"], tol["tie_absolute"]):
                breaks.append({"period": row.get("period", i), "expected_closing": exp, "reported_closing": row["closing"]})
            if float(row["closing"]) < 0:
                negs.append(row.get("period", i))
            if i + 1 < len(rf) and not close(float(row["closing"]), float(rf[i + 1]["opening"]), tol["tie_relative"], tol["tie_absolute"]):
                breaks.append({"period": row.get("period", i), "issue": "closing != next opening", "closing": row["closing"], "next_opening": rf[i + 1]["opening"]})
        rec["cash_rollforward"] = {"periods": len(rf), "breaks": breaks, "negative_closing_periods": negs}
        if breaks:
            flag("CASH_ROLLFORWARD_BREAK", "%d cash roll-forward break(s); first: %s" % (len(breaks), json.dumps(breaks[0])))
        if negs:
            flag("NEGATIVE_CASH", "Negative closing cash in period(s): %s. Check the document shows how this is funded (F15/F4)." % ", ".join(map(str, negs[:10])))
    bs = d.get("balance_sheet")
    if bs:
        bad = []
        for row in bs:
            diff = float(row["assets"]) - float(row["liabilities"]) - float(row["equity"])
            if not close(diff, 0.0, 0.0, tol["tie_absolute"]):
                bad.append({"period": row.get("period"), "assets": row["assets"], "liabilities_plus_equity": float(row["liabilities"]) + float(row["equity"]), "difference": diff})
        rec["balance_sheet"] = {"periods": len(bs), "unbalanced": bad}
        if bad:
            flag("BALANCE_SHEET_UNBALANCED", "%d period(s) where assets != liabilities + equity; first: %s" % (len(bad), json.dumps(bad[0])))

    # mapping to red flags (read by score_audit.py)
    rf_map = {"NPV_MISMATCH": "RF-04", "IRR_MISMATCH": "RF-04", "MIRR_MISMATCH": "RF-04", "PAYBACK_MISMATCH": "RF-04",
              "BREAKEVEN_MISMATCH": "RF-04", "DSCR_MISMATCH": "RF-04", "RATE_BASIS_MISMATCH": "RF-05",
              "SOURCES_USES_UNBALANCED": "RF-03", "CASH_ROLLFORWARD_BREAK": "RF-03", "BALANCE_SHEET_UNBALANCED": "RF-03",
              "TERMINAL_VALUE_DRIVES_NPV": "RF-09"}
    res["flag_to_red_flag"] = rf_map
    res["red_flags_implied"] = sorted({rf_map[f["code"]] for f in flags if f["code"] in rf_map})
    res["any_comparison_outside_tolerance"] = any(not c["within_tolerance"] for c in res["comparisons"])

    json.dump(res, open(a.out, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    print("Recalculation written to", a.out)
    for c in res["comparisons"]:
        print("  %-26s claimed=%-14s recomputed=%-14s %s" % (c["metric"], c["claimed"], None if c["recomputed"] is None else round(c["recomputed"], 6), "OK" if c["within_tolerance"] else "OUTSIDE TOLERANCE"))
    for f in flags:
        print("  FLAG %s: %s" % (f["code"], f["detail"]))
    for w in warnings:
        print("  WARN:", w)
    print("Red flags implied:", res["red_flags_implied"] or "none")


if __name__ == "__main__":
    main()
