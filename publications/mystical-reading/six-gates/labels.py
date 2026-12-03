"""Index every label's predicted name by its spelling, and report spellings named differently.

Writes labels.csv: one row per label spelling, with the scans it occurs on and
the name or names it was given. Single signs are listed but not reported, since
on list pages they stand for numbers, directions or initials whose sense
depends on the list.

    python publications/mystical-reading/six-gates/labels.py          # add --list to show those spellings
"""
import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def core(text):
    """The name part of a label reading: before a colon, or the meaning after a Hebrew-style name."""
    head = text.split(":")[0].strip()
    parts = [p.strip() for p in head.split(",")]
    if len(parts) > 1 and re.fullmatch(r"[A-Z][\w'\-]*(?:-[\w']+)*", parts[0]) and " " not in parts[0]:
        return parts[1].rstrip(".")
    return parts[0].rstrip(".")


def main():
    names, scans = defaultdict(list), defaultdict(set)
    for path in sorted((HERE / "pages").glob("scan-*.json")):
        page = json.loads(path.read_text(encoding="utf-8"))
        layout = json.loads((HERE / "work" / "layout" / path.name).read_text(encoding="utf-8"))
        for panel in layout["panels"]:
            for unit in panel["units"]:
                if unit["kind"].startswith("label") and unit["id"] in page.get("units", {}):
                    text = page["units"][unit["id"]]
                    names[unit["eva"]].append((page["scan"], unit["id"], text))
                    scans[unit["eva"]].add(page["scan"])
    rows, differ = [], []
    for spelling in sorted(names, key=lambda s: (-len(names[s]), s)):
        cores = sorted({core(t) for _, _, t in names[spelling]})
        rows.append({"spelling": spelling, "occurrences": len(names[spelling]),
                     "scans": " ".join(str(n) for n in sorted(scans[spelling])),
                     "names": " | ".join(cores)})
        if len(cores) > 1 and len(spelling.replace(" ", "")) > 1:
            differ.append((spelling, names[spelling]))
    with (HERE / "labels.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} label spellings, {sum(r['occurrences'] for r in rows)} labels; "
          f"{len(differ)} spellings of two or more signs carry different names")
    if "--list" in sys.argv:
        for spelling, uses in differ:
            print(f"  {spelling}")
            for scan, uid, text in uses:
                print(f"     {scan:>3} {uid:<12} {text}")


if __name__ == "__main__":
    main()
