import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "scripts", "financial_recalc.py")


def run(payload):
    with tempfile.TemporaryDirectory() as d:
        i, o = os.path.join(d, "in.json"), os.path.join(d, "out.json")
        with open(i, "w") as f:
            json.dump(payload, f)
        subprocess.run([sys.executable, SCRIPT, i, "--out", o], check=True, capture_output=True)
        with open(o) as f:
            return json.load(f)


class T(unittest.TestCase):
    def test_npv_irr_known_values(self):
        r = run({"period": "annual", "cash_flows": [-100, 110], "discount_rate": 0.10, "discount_rate_basis": "effective_annual",
                 "claimed": {"npv": 0.0, "irr": 0.10}})
        self.assertAlmostEqual(r["npv"], 0.0, places=6)
        self.assertAlmostEqual(r["irr_roots_annual_effective"][0], 0.10, places=6)
        self.assertEqual(r["flags"], [])

    def test_npv_three_flows(self):
        r = run({"period": "annual", "cash_flows": [-100, 50, 60], "discount_rate": 0.10, "discount_rate_basis": "effective_annual"})
        self.assertAlmostEqual(r["npv"], -100 + 50 / 1.1 + 60 / 1.21, places=6)

    def test_wrong_claimed_npv_is_flagged(self):
        r = run({"period": "annual", "cash_flows": [-100, 50, 60], "discount_rate": 0.10, "discount_rate_basis": "effective_annual",
                 "claimed": {"npv": 25.0}})
        self.assertIn("NPV_MISMATCH", [f["code"] for f in r["flags"]])
        self.assertIn("RF-04", r["red_flags_implied"])

    def test_annual_rate_on_monthly_flows_is_flagged(self):
        cfs = [-1200] + [110] * 12
        wrong = sum(cf / (1.12) ** i for i, cf in enumerate(cfs))  # annual 12% used as a per-month rate
        r = run({"period": "monthly", "cash_flows": cfs, "discount_rate": 0.12, "discount_rate_basis": "effective_annual",
                 "claimed": {"npv": wrong}})
        self.assertIn("RATE_BASIS_MISMATCH", [f["code"] for f in r["flags"]])
        self.assertIn("RF-05", r["red_flags_implied"])

    def test_correct_monthly_conversion_passes(self):
        cfs = [-1200] + [110] * 12
        rp = 1.12 ** (1 / 12) - 1
        good = sum(cf / (1 + rp) ** i for i, cf in enumerate(cfs))
        r = run({"period": "monthly", "cash_flows": cfs, "discount_rate": 0.12, "discount_rate_basis": "effective_annual",
                 "claimed": {"npv": round(good, 2)}})
        self.assertEqual(r["flags"], [])

    def test_multiple_irr_roots_detected(self):
        r = run({"period": "annual", "cash_flows": [-100, 230, -132], "discount_rate": 0.05, "discount_rate_basis": "effective_annual"})
        self.assertEqual(len(r["irr_roots_per_period"]), 2)
        self.assertIn("MULTIPLE_SIGN_CHANGES", [f["code"] for f in r["flags"]])
        self.assertFalse(r["irr_unique"])

    def test_no_irr_when_no_sign_change(self):
        r = run({"period": "annual", "cash_flows": [-100, -10, -5], "discount_rate": 0.1, "discount_rate_basis": "effective_annual",
                 "claimed": {"irr": 0.2}})
        self.assertEqual(r["irr_roots_per_period"], [])
        self.assertIn("IRR_MISMATCH", [f["code"] for f in r["flags"]])

    def test_payback_interpolation(self):
        r = run({"period": "annual", "cash_flows": [-100, 60, 60], "discount_rate": 0.1, "discount_rate_basis": "effective_annual"})
        self.assertAlmostEqual(r["payback_periods"], 1 + 40 / 60, places=6)

    def test_payback_never_reached_flagged(self):
        r = run({"period": "annual", "cash_flows": [-100, 10, 10], "discount_rate": 0.1, "discount_rate_basis": "effective_annual",
                 "claimed": {"payback_years": 2.0}})
        self.assertIn("PAYBACK_MISMATCH", [f["code"] for f in r["flags"]])

    def test_break_even_and_nonpositive_contribution(self):
        r = run({"unit_economics": {"price": 10, "variable_cost_per_unit": 6, "fixed_costs_per_period": 4000, "claimed_break_even_units": 1000}})
        self.assertAlmostEqual(r["break_even_units"], 1000)
        r = run({"unit_economics": {"price": 5, "variable_cost_per_unit": 6, "fixed_costs_per_period": 4000, "claimed_break_even_units": 1000}})
        self.assertIsNone(r["break_even_units"])
        self.assertIn("BREAKEVEN_WITH_NONPOSITIVE_CONTRIBUTION", [f["code"] for f in r["flags"]])

    def test_reconciliation(self):
        r = run({"sources_uses": {"sources": {"equity": 600, "loan": 300}, "uses": {"capex": 800, "wc": 150}},
                 "cash_rollforward": [{"period": "M1", "opening": 0, "net_flow": -50, "closing": -50},
                                      {"period": "M2", "opening": -50, "net_flow": 20, "closing": -20},
                                      {"period": "M3", "opening": -25, "net_flow": 10, "closing": -15}],
                 "balance_sheet": [{"period": "Y1", "assets": 1000, "liabilities": 400, "equity": 590}]})
        codes = [f["code"] for f in r["flags"]]
        for c in ("SOURCES_USES_UNBALANCED", "CASH_ROLLFORWARD_BREAK", "NEGATIVE_CASH", "BALANCE_SHEET_UNBALANCED"):
            self.assertIn(c, codes)
        self.assertEqual(set(r["red_flags_implied"]), {"RF-03"})

    def test_terminal_value_dependency(self):
        r = run({"period": "annual", "cash_flows": [-100, 20, 20, 120], "terminal_value_in_last_flow": 100,
                 "discount_rate": 0.10, "discount_rate_basis": "effective_annual"})
        self.assertIn("TERMINAL_VALUE_DRIVES_NPV", [f["code"] for f in r["flags"]])

    def test_dscr(self):
        r = run({"debt": {"cfads": [120, 90, 150], "debt_service": [100, 100, 100]}})
        self.assertAlmostEqual(r["dscr_min"], 0.9)
        self.assertIn("DSCR_BELOW_ONE", [f["code"] for f in r["flags"]])


if __name__ == "__main__":
    unittest.main()
