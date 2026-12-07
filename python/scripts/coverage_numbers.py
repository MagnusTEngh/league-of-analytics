#!/usr/bin/env python3
"""Replace the coverage numbers block in docs/reference/coverage.md.

Reads coverage.json (written by `coverage json`) and rewrites the content
between the coverage markers for each language section. Run from python/.
"""

import json
import re
import sys
from pathlib import Path

MARKERS = {"python": ("<!-- coverage:python:start -->", "<!-- coverage:python:end -->")}


def python_block(coverage_json: Path) -> str:
    totals = json.loads(coverage_json.read_text())["totals"]
    lines = f"{totals['covered_lines']}/{totals['num_statements']}"
    branches = f"{totals['covered_branches']}/{totals['num_branches']}"
    return (
        "| Metric | Value |\n"
        "|---|---|\n"
        f"| Coverage | {totals['percent_covered_display']}% |\n"
        f"| Statements | {lines} |\n"
        f"| Branches | {branches} |\n"
    )


def main() -> int:
    page = Path("../docs/reference/coverage.md")
    coverage_json = Path("coverage.json")
    if not page.exists() or not coverage_json.exists():
        print("coverage.md or coverage.json missing; nothing to update")
        return 0

    content = page.read_text()
    start, end = MARKERS["python"]
    pattern = re.compile(re.escape(start) + r".*?" + re.escape(end), re.DOTALL)
    replacement = f"{start}\n{python_block(coverage_json)}{end}"
    updated, count = pattern.subn(replacement, content)
    if count == 0:
        print("coverage markers not found in coverage.md", file=sys.stderr)
        return 1
    page.write_text(updated)
    print(f"Updated coverage numbers in {page}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
