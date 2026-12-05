#!/usr/bin/env python3
"""Renders references/standard-checklist.md from references/checks.json (the single source of truth).
Run after editing checks.json:  python3 scripts/render_checklist.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "references", "checks.json"), encoding="utf-8"))
L = ["# Standard checklist (generated from checks.json - do not edit by hand)", "",
     "Checklist v%s. Derived from the economic-feasibility-studies SKILL.md (sha256 `%s`)." % (C["meta"]["checklist_version"], C["meta"]["derived_from_sha256"]), "",
     C["meta"]["note"], "",
     "Weights: critical = 3, major = 2, minor = 1. Points: pass 1, partial 0.5, fail 0. Tiers: S = screen, T = standard, F = full.",
     "Business-plan profile: `same` = applies as written, `adapt` = applies with the wording note, `not_required` = excluded for business plans.", "", "## Contents", ""]
for g, n in C["groups"].items():
    L.append("- %s. %s" % (g, n))
L.append("")
cur = None
for c in C["checks"]:
    if c["group"] != cur:
        cur = c["group"]
        L += ["", "## %s. %s" % (cur, C["groups"][cur]), ""]
    t = "".join(x[0].upper() if x != "standard" else "T" for x in c["tiers"]).replace("SCREEN", "S")
    t = "/".join({"screen": "S", "standard": "T", "full": "F"}[x] for x in c["tiers"])
    L.append("### %s - %s" % (c["id"], c["title"]))
    L.append("")
    L.append("*Severity:* %s | *Tiers:* %s | *Business plan:* %s | *Standard reference:* %s" % (c["severity"], t, c["bp"], c["source"]))
    if c.get("bp_note"):
        L.append("*Business-plan note:* %s" % c["bp_note"])
    if c.get("conditional"):
        L.append("*Conditional:* %s" % c["conditional"])
    if c.get("artifact_dependent"):
        L.append("*May be `not_assessable`* when the model/file it depends on was not provided but is referenced by the document.")
    if c.get("negative_check"):
        L.append("*Absence-type check:* `pass` may rest on a documented full-text search (`searched_for`) instead of quotes.")
    L += ["", "**Requirement.** " + c["requirement"], "",
          "- **Pass:** " + c["pass"], "- **Partial:** " + c["partial"], "- **Fail:** " + c["fail"], "- **Fix:** " + c["fix"], ""]
L += ["", "## Red flags", "", "| ID | Severity | Red flag | Linked checks |", "|---|---|---|---|"]
for r in C["red_flags"]:
    L.append("| %s | %s | %s | %s |" % (r["id"], r["severity"], r["title"], ", ".join(r["linked_checks"])))
open(os.path.join(ROOT, "references", "standard-checklist.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("written references/standard-checklist.md (%d checks)" % len(C["checks"]))
