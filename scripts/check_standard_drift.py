#!/usr/bin/env python3
"""Detects whether the economic-feasibility-studies standard changed since this checklist was derived.
Usage: python3 scripts/check_standard_drift.py <path/to/current/economic-feasibility-studies/SKILL.md>
Exit 0 = identical, 3 = changed (re-derive/extend references/checks.json, then bump checklist_version)."""
import hashlib, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "references", "checks.json"), encoding="utf-8"))
if len(sys.argv) != 2:
    sys.exit("usage: check_standard_drift.py <current SKILL.md of the standard>")
h = hashlib.sha256(open(sys.argv[1], "rb").read()).hexdigest()
if h == C["meta"]["derived_from_sha256"]:
    print("OK: the standard is unchanged since checklist v%s." % C["meta"]["checklist_version"]); sys.exit(0)
print("DRIFT: the standard changed.\n  checklist built from: %s\n  current file        : %s" % (C["meta"]["derived_from_sha256"], h))
print("Diff it against references/standard-source.md, update references/checks.json, re-run render_checklist.py and the tests.")
sys.exit(3)
