#!/usr/bin/env python3
"""Fetch full-size scans of Beinecke MS 408 from Yale's image server.

Usage:
    python3 scripts/fetch_sources.py f78r f2v 1006231
    python3 scripts/fetch_sources.py --all

A folio label is looked up in the repository's scan register
(inputs/facsimile/scan-register.csv); a bare number is taken as a Yale image
number. Files are saved as PNG in assets/source/, which git ignores.
Images: Beinecke Rare Book and Manuscript Library, Yale University.
"""
from __future__ import annotations

import csv
import re
import sys
import urllib.request
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
REPO = PROJECT.parent.parent
REGISTER = REPO / "inputs" / "facsimile" / "scan-register.csv"
OUT = PROJECT / "assets" / "source"
URL = "https://collections.library.yale.edu/iiif/2/{oid}/full/full/0/default.png"

# The scans the film is built from. Extend as scenes are built.
SHORTLIST = [
    # garden
    "f2v", "f9v", "f93r", "f33v", "f16v", "f6v", "f25v", "f40v", "f3r",
    "f11v", "f56r", "f34v", "f35v", "f33r", "f17r", "f46v", "f13r", "f14v",
    "f31v", "f38v", "f39r", "f47v", "f55v", "f56v", "f87v", "f96r",
    # baths
    "f78r", "f75r", "f82r", "f84r",
    # sky and title, and the Rosettes foldout, which is the last of them
    # (image numbers, because several panels share one scan)
    "1006200", "1006201", "1006202", "1006203", "1006204", "1006205",
    "1006206", "1006207", "1006196", "1006197", "1006199", "1006229",
    "1006231",
]


def register() -> dict[str, str]:
    """Map each folio or panel label in the scan register to its image number."""
    table: dict[str, str] = {}
    with REGISTER.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            match = re.search(r"child_oid=(\d+)", row["yale_image_record"])
            if not match:
                continue
            for label in re.split(r"[;,/]| and ", row["folio_or_panels"]):
                label = label.strip()
                if label:
                    table.setdefault(label, match.group(1))
    return table


def fetch(name: str, oid: str) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / f"{name}_{oid}.png"
    if target.exists() and target.stat().st_size > 100_000:
        print(f"have   {target.name}")
        return target
    request = urllib.request.Request(
        URL.format(oid=oid), headers={"User-Agent": "promo-video-fetch"}
    )
    with urllib.request.urlopen(request, timeout=180) as response:
        target.write_bytes(response.read())
    print(f"fetched {target.name} ({target.stat().st_size / 1e6:.1f} MB)")
    return target


def main(args: list[str]) -> int:
    wanted = SHORTLIST if args == ["--all"] else args
    if not wanted:
        print(__doc__)
        return 1
    table = register()
    missing = []
    for item in wanted:
        if item.isdigit():
            fetch("img", item)
        elif item in table:
            fetch(item, table[item])
        else:
            missing.append(item)
    if missing:
        print("not in the scan register:", ", ".join(missing))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
