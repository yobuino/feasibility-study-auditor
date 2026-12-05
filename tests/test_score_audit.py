import copy, json, os, subprocess, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EX = os.path.join(ROOT, "examples", "weak-study")
SCORE = os.path.join(ROOT, "scripts", "score_audit.py")


def load(name):
    with open(os.path.join(EX, name)) as f:
        return json.load(f)


def run(findings, recalc=True):
    with tempfile.TemporaryDirectory() as d:
        fp, out = os.path.join(d, "f.json"), os.path.join(d, "o.json")
        with open(fp, "w") as f:
            json.dump(findings, f)
        cmd = [sys.executable, SCORE, fp, "--document", os.path.join(EX, "document.txt"), "--out", out]
        if recalc:
            cmd += ["--recalc", os.path.join(EX, "recalc_result.json")]
        p = subprocess.run(cmd, capture_output=True, text=True)
        res = None
        if p.returncode == 0:
            with open(out) as f:
                res = json.load(f)
        return p.returncode, p.stdout, res


def chk(F, cid):
    return next(c for c in F["checks"] if c["id"] == cid)


class T(unittest.TestCase):
    def test_baseline_valid_and_does_not_conform(self):
        rc, out, r = run(load("findings.json"))
        self.assertEqual(rc, 0, out)
        self.assertEqual(r["verdict"], "Does not conform")
        self.assertLess(r["score"], 15)

    def test_fabricated_quote_rejected(self):
        F = load("findings.json")
        chk(F, "J1")["evidence"][0]["quote"] = "The study includes a full assumptions ledger."
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("quote not found", out)

    def test_wrong_location_rejected(self):
        F = load("findings.json")
        chk(F, "J1")["evidence"][0]["location"] = "L40"
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("Fix the location", out)

    def test_missing_check_rejected(self):
        F = load("findings.json")
        F["checks"] = [c for c in F["checks"] if c["id"] != "G1"]
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("G1: missing finding", out)

    def test_pass_without_evidence_rejected(self):
        F = load("findings.json")
        c = chk(F, "J1")
        c["evidence"] = []
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)

    def test_na_not_allowed_on_unconditional_check(self):
        F = load("findings.json")
        c = chk(F, "G1")
        c.update({"status": "not_applicable", "na_reason": "we decided it does not apply here"})
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("not_applicable is not allowed", out)

    def test_b3_must_match_spot_check(self):
        F = load("findings.json")
        c = chk(F, "B3")
        c.update({"status": "pass", "evidence": [{"location": "L20", "quote": "The Algerian bottled water market is worth 300 billion DZD."}], "gap": ""})
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("B3: status", out)

    def test_f13_cannot_pass_against_recalc(self):
        F = load("findings.json")
        c = chk(F, "F13")
        c.update({"status": "pass", "gap": "", "evidence": [{"location": "L10", "quote": "NPV | 48,500,000 DZD"}]})
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("F13", out)

    def test_recalc_implied_red_flag_cannot_be_omitted(self):
        F = load("findings.json")
        F["red_flags"] = [r for r in F["red_flags"] if r["id"] != "RF-03"]
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("RF-03", out)

    def test_f13_pass_without_recalc_rejected(self):
        F = load("findings.json")
        c = chk(F, "F13")
        c.update({"status": "pass", "gap": "", "evidence": [{"location": "L10", "quote": "NPV | 48,500,000 DZD"}]})
        rc, out, _ = run(F, recalc=False)
        self.assertEqual(rc, 1)
        self.assertIn("requires the independent recalculation", out)

    def test_spot_check_minimum_enforced(self):
        F = load("findings.json")
        F["number_spot_check"] = F["number_spot_check"][:3]
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("at least 10", out)

    def test_tier_screen_excludes_checks(self):
        F = load("findings.json")
        F["meta"]["tier_assessed"] = "screen"
        F["checks"].append({"id": "J4", "status": "fail", "gap": "Screen package missing decision card, unit economics and next tests.",
                            "evidence": [], "searched_for": ["decision card", "next tests"]})
        rc, out, r = run(F)
        self.assertEqual(rc, 0, out)
        self.assertEqual(r["tier_assessed"], "screen")
        self.assertLess(r["required_checks"], 30)

    def test_dismissed_flag_needs_reason(self):
        F = load("findings.json")
        for r in F["red_flags"]:
            if r["id"] == "RF-08":
                r["confirmed"] = False
        rc, out, _ = run(F)
        self.assertEqual(rc, 1)
        self.assertIn("dismissed_reason", out)


if __name__ == "__main__":
    unittest.main()
