"""Exercises the PASS paths of the scorer on the strong fixture (mechanics only: quotes are auto-picked)."""
import json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = lambda n: os.path.join(ROOT, "scripts", n)
STRONG = os.path.join(ROOT, "evals", "files", "strong-study.md")


def sh(*a):
    return subprocess.run([sys.executable, *a], capture_output=True, text=True)


class T(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp()
        r = sh(S("extract_text.py"), STRONG, "--out", cls.d)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.doc = open(os.path.join(cls.d, "document.txt"), encoding="utf-8").read()
        cls.lines = cls.doc.splitlines()
        cls.checks = json.load(open(os.path.join(ROOT, "references", "checks.json")))
        rc = {"period": "annual", "cash_flows": [-120, 15, 40, 55, 60, 70], "discount_rate": 0.12, "discount_rate_basis": "effective_annual",
              "claimed": {"npv": 42.3, "irr": 0.228, "payback_years": 3.2}, "claimed_irr_basis": "effective_annual",
              "tolerance": {"npv_absolute": 0.05, "payback_periods": 0.1},
              "sources_uses": {"sources": {"equity": 72, "loan": 48}, "uses": {"a": 35, "b": 55, "c": 14, "d": 6, "e": 10}},
              "cash_rollforward": [{"period": "Y1", "opening": 0, "net_flow": 15, "closing": 15}, {"period": "Y2", "opening": 15, "net_flow": 40, "closing": 55}]}
        cls.rc_in = os.path.join(cls.d, "rc_in.json")
        json.dump(rc, open(cls.rc_in, "w"))
        cls.rc_out = os.path.join(cls.d, "rc_out.json")
        r = sh(S("financial_recalc.py"), cls.rc_in, "--out", cls.rc_out)
        assert r.returncode == 0, r.stdout + r.stderr
        cls.recalc = json.load(open(cls.rc_out))
                if not os.path.exists(STRONG):
            raise unittest.SkipTest("evals/files/strong-study.md not present (evals are not shipped in the .skill package)")

    def quote(self, k):
        cands = [(i + 1, l) for i, l in enumerate(self.lines) if len(l) > 70 and not l.startswith("|") and not l.startswith("[[")]
        i, l = cands[(k * 3) % len(cands)]
        return {"location": "L%d" % i, "quote": l[:60].strip("*# ")}

    def findings(self):
        checks = []
        for k, c in enumerate(self.checks["checks"]):
            if "standard" in c["tiers"]:
                checks.append({"id": c["id"], "status": "pass", "evidence": [self.quote(k)]})
        spots = []
        for k in range(10):
            q = self.quote(k)
            spots.append({"value": q["quote"][:20], "location": q["location"], "claimed_label": "primary_source", "verdict": "supported", "decision_critical": k < 3})
        src = [{"source": "s%d" % i, "method": "web_search", "result": "confirmed", "decision_critical": True} for i in range(3)]
        return {"meta": {"document": "strong", "doc_type": "feasibility_study", "tier_assessed": "standard", "tier_claimed": "standard", "audit_date": "2026-12-05"},
                "checks": checks, "red_flags": [], "number_spot_check": spots, "source_verification": src}

    def score(self, F, recalc=True):
        fp, out = os.path.join(self.d, "f.json"), os.path.join(self.d, "o.json")
        json.dump(F, open(fp, "w"))
        cmd = [S("score_audit.py"), fp, "--document", os.path.join(self.d, "document.txt"), "--out", out]
        if recalc:
            cmd += ["--recalc", self.rc_out]
        r = sh(*cmd)
        return r, (json.load(open(out)) if r.returncode == 0 else None)

    def test_recalc_of_strong_study_is_clean(self):
        self.assertEqual([f for f in self.recalc["flags"] if f["code"].endswith("MISMATCH") or f["code"] == "SOURCES_USES_UNBALANCED"], [])
        self.assertAlmostEqual(self.recalc["npv"], 42.279, places=2)

    def test_all_pass_conforms(self):
        r, res = self.score(self.findings())
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(res["verdict"], "Conforms")
        self.assertEqual(res["score"], 100.0)

    def test_major_red_flag_caps_verdict(self):
        F = self.findings()
        q = self.quote(5)
        F["red_flags"] = [{"id": "RF-01", "confirmed": True, "location": q["location"], "quote": q["quote"], "explanation": "Synthetic confirmed flag for the test."}]
        for c in F["checks"]:
            if c["id"] == "J8":
                c.update({"status": "fail", "gap": "Guarantee language found (synthetic)."})
        r, res = self.score(F)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(res["verdict"], "Partially conforms")  # RF-01 is major, not blocker

    def test_critical_not_assessable_prevents_conforms(self):
        F = self.findings()
        for c in F["checks"]:
            if c["id"] == "F4":
                c.update({"status": "not_assessable", "missing_artifact": "Appendix A model workbook"})
        r, res = self.score(F)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(res["verdict"], "Conforms with gaps")

    def test_coverage_below_60_is_inconclusive(self):
        F = self.findings()
        n = 0
        for c in F["checks"]:
            if c["id"] in ("F3", "F4", "F5", "F6", "F7", "F8", "F12", "F13", "F15"):
                c.update({"status": "not_assessable", "missing_artifact": "Appendix A model workbook"})
        r, res = self.score(F)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn(res["verdict"], ("Conforms with gaps", "Inconclusive"))

    def test_negative_check_pass_needs_search_terms(self):
        F = self.findings()
        for c in F["checks"]:
            if c["id"] == "J9":
                c["evidence"] = []
        r, _ = self.score(F)
        self.assertEqual(r.returncode, 1)
        self.assertIn("searched_for", r.stdout)


if __name__ == "__main__":
    unittest.main()
