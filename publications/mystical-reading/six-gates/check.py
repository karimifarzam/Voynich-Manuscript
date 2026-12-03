"""Check the page readings against the layout: every unit present, lengths in range, fields filled.

    python publications/mystical-reading/six-gates/check.py            # every scan
    python publications/mystical-reading/six-gates/check.py 127 134    # a range of scans
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LAYOUT = HERE / "work" / "layout"
PAGES = HERE / "pages"
LIMITS = {"shows": 45, "gist": 30, "why": 35}
FORBIDDEN = re.compile(r"YHWH|YHVH|Yahweh|Jehovah|\*\*|^#", re.M)


def count(text):
    return len(text.split())


def check(number):
    problems = []
    layout = json.loads((LAYOUT / f"scan-{number:03d}.json").read_text(encoding="utf-8"))
    path = PAGES / f"scan-{number:03d}.json"
    if not path.exists():
        return [f"scan {number}: no reading yet"]
    try:
        page = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        return [f"scan {number}: not valid JSON ({error})"]
    if page.get("scan") != number:
        problems.append("the scan number is missing or wrong")
    for field, limit in LIMITS.items():
        text = page.get(field, "")
        if not isinstance(text, str) or not text.strip():
            problems.append(f"'{field}' is empty")
        elif count(text) > limit + 8:
            problems.append(f"'{field}' has {count(text)} words; keep it near {limit}")
    units = page.get("units", {})
    wanted = [u for p in layout["panels"] for u in p["units"]]
    ids = [u["id"] for u in wanted]
    for extra in sorted(set(units) - set(ids)):
        problems.append(f"{extra} is not a unit of this scan")
    for unit in wanted:
        text = units.get(unit["id"])
        if not isinstance(text, str) or not text.strip():
            problems.append(f"{unit['id']} is missing")
            continue
        if FORBIDDEN.search(text):
            problems.append(f"{unit['id']} spells out the Name or uses markup")
        words, mine = unit["words"], count(text)
        if unit["kind"] in ("paragraph", "ring of writing") and words >= 12:
            if not 1.0 <= mine / words <= 2.1:
                problems.append(f"{unit['id']}: {mine} English words for {words} original; aim for 1.2 to 1.8 times")
        elif unit["kind"].startswith("label") or "line" in unit["kind"]:
            if mine > max(12, 3 * words + 6):
                problems.append(f"{unit['id']}: a label or set-apart line of {mine} words is too long")
        elif unit["kind"] == "spoke of writing" and mine < 2:
            problems.append(f"{unit['id']}: a spoke needs at least three words")
    return [f"scan {number}: {p}" for p in problems]


def main():
    numbers = sorted(int(p.stem.split("-")[1]) for p in LAYOUT.glob("scan-*.json"))
    if len(sys.argv) == 3:
        numbers = [n for n in numbers if int(sys.argv[1]) <= n <= int(sys.argv[2])]
    problems = [p for n in numbers for p in check(n)]
    for problem in problems:
        print(problem)
    done = sum((PAGES / f"scan-{n:03d}.json").exists() for n in numbers)
    print(f"{done} of {len(numbers)} scans written; {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
