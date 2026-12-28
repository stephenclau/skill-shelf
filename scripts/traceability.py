#!/usr/bin/env python3
"""Build the traceability matrix from docs/requirements.md and JUnit XML in reports/.

Works with any language that writes JUnit XML. A test names its requirement with a
"req" property (pytest marker) or in the test name, such as test_REQ_101_login.
"""
import re
import sys
from pathlib import Path

from defusedxml import ElementTree as ET


def build(root):
    """Return (matrix markdown, list of problems)."""
    root = Path(root)
    text = (root / "docs/requirements.md").read_text(encoding="utf-8")
    rows = re.findall(r"^\|\s*(REQ-\d+)\s*\|\s*(.+?)\s*\|\s*$", text, re.M)
    found = {req: [] for req, _ in rows}
    problems = []
    if len(found) != len(rows):
        problems.append("Duplicate requirement ID")
    for report in sorted((root / "reports").glob("*.xml")):
        for case in ET.parse(report).iter("testcase"):
            name = case.get("name", "?")
            tags = {p.get("value") for p in case.iter("property") if p.get("name") == "req"}
            tags |= {f"REQ-{n}" for n in re.findall(r"REQ[-_](\d+)", name.split("[")[0])}
            if case.find("failure") is not None or case.find("error") is not None:
                status = "fail"
            else:
                status = "skip" if case.find("skipped") is not None else "pass"
            if not tags:
                problems.append(f"{name} has no requirement ID")
            for tag in sorted(tags):
                if tag in found:
                    found[tag].append((name, status))
                else:
                    problems.append(f"{name} names {tag}, which is not in requirements.md")
    lines = ["# Traceability matrix", "", "| ID | Requirement | Tests | Status |", "|---|---|---|---|"]
    for req, description in rows:
        statuses = [status for _, status in found[req]]
        if not statuses:
            result = "NO TEST"
        elif all(status == "pass" for status in statuses):
            result = "PASS"
        else:
            result = "NOT MET"
        if result != "PASS":
            problems.append(f"{req} is {result}")
        names = sorted({name.split("[")[0] for name, _ in found[req]})
        lines.append(f"| {req} | {description} | {', '.join(names) or '-'} ({len(statuses)}) | {result} |")
    return "\n".join(lines) + "\n", problems


if __name__ == "__main__":
    matrix, problems = build(".")
    Path("reports").mkdir(exist_ok=True)
    Path("reports/traceability.md").write_text(matrix, encoding="utf-8")
    print(matrix)
    for problem in problems:
        print("PROBLEM:", problem)
    sys.exit(1 if problems else 0)
