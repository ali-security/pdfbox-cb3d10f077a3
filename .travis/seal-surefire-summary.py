#!/usr/bin/env python3
"""Print per-module surefire totals, every skipped test with its reason, and grand totals last."""
import glob
import os
import xml.etree.ElementTree as ET

modules = {}
skipped = []
for path in sorted(glob.glob("**/target/surefire-reports/TEST-*.xml", recursive=True)):
    module = path.split(os.sep + "target" + os.sep)[0]
    root = ET.parse(path).getroot()
    totals = modules.setdefault(module, [0, 0, 0, 0])
    for i, key in enumerate(("tests", "failures", "errors", "skipped")):
        totals[i] += int(root.get(key, "0"))
    for case in root.iter("testcase"):
        skip = case.find("skipped")
        if skip is not None:
            reason = skip.get("message") or (skip.text or "").strip() or "no message"
            skipped.append("%s#%s: %s" % (case.get("classname"), case.get("name"), reason))

print("=== Surefire summary per module ===")
grand = [0, 0, 0, 0]
for module, t in sorted(modules.items()):
    print("%-16s Tests run: %d, Failures: %d, Errors: %d, Skipped: %d" % (module, t[0], t[1], t[2], t[3]))
    grand = [a + b for a, b in zip(grand, t)]
print("=== Skipped tests (%d) ===" % len(skipped))
for line in skipped:
    print("SKIPPED " + line)
passed = grand[0] - grand[1] - grand[2] - grand[3]
print("=== TOTAL Tests run: %d, Passed: %d, Failures: %d, Errors: %d, Skipped: %d ===" % (grand[0], passed, grand[1], grand[2], grand[3]))
raise SystemExit(1 if grand[0] == 0 or grand[1] or grand[2] else 0)
