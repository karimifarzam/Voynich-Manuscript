"""Enumerate zodiac identities consistent with immediately adjacent extant anchors."""

import argparse
import csv
from itertools import groupby, product
from pathlib import Path


# Morgan M.722 f18r. English names normalize the Latin labels in catalogue order.
CLOCKWISE = (
    "Gemini", "Taurus", "Aries", "Pisces", "Aquarius", "Capricorn",
    "Sagittarius", "Scorpio", "Libra", "Virgo", "Leo", "Cancer",
)
FORWARD = CLOCKWISE[::-1]
POSITION = {name: i for i, name in enumerate(FORWARD)}

# Visible emblem identifications, in the panel order documented in the README.
PANELS = (
    ("f70v2", "Pisces"), ("f70v1", "Aries"), ("f71r", "Aries"),
    ("f71v", "Taurus"), ("f72r1", "Taurus"), ("f72r2", "Gemini"),
    ("f72r3", "Cancer"), ("f72v3", "Leo"), ("f72v2", "Virgo"),
    ("f72v1", "Libra"), ("f73r", "Scorpio"), ("f73v", "Sagittarius"),
)


def candidates(left, right, width, allow_repeat, skipped_signs):
    """Enumerate from all twelve identities. Each absent end supplies no constraint."""
    matches = []
    for path in product(FORWARD, repeat=width):
        chain = tuple(sign for sign in (left, *path, right) if sign)
        steps = [
            (POSITION[b] - POSITION[a]) % len(FORWARD)
            for a, b in zip(chain, chain[1:])
        ]
        skips = sum(max(0, step - 1) for step in steps)
        if (allow_repeat or 0 not in steps) and skips <= skipped_signs:
            matches.append(path)
    return matches


def trial(mode, entries, start, width, allow_repeat=True, skipped_signs=0):
    hidden = entries[start:start + width]
    left = entries[start - 1] if start > 0 else ("", "")
    right = entries[start + width] if start + width < len(entries) else ("", "")
    matches = candidates(left[1], right[1], width, allow_repeat, skipped_signs)
    expected = tuple(sign for _, sign in hidden)
    if not all([left[0], right[0]]):
        status = "endpoint-unscored"
    elif len(matches) == 1:
        status = "unique-correct" if expected in matches else "unique-mismatch"
    else:
        status = "ambiguous-includes-reference" if expected in matches else "no-reference-match"
    return {
        "mode": mode, "masked_panels": "+".join(folio for folio, _ in hidden),
        "left_anchor_panels": left[0], "left_sign": left[1],
        "right_anchor_panels": right[0], "right_sign": right[1],
        "retained_repeat_allowed": int(allow_repeat), "skipped_sign_budget": skipped_signs,
        "candidate_count": len(matches),
        "candidate_paths": " | ".join(" > ".join(path) for path in matches),
        "reference_path": " > ".join(expected), "status": status,
    }


def all_trials():
    for i in range(len(PANELS)):
        yield trial("single-panel", PANELS, i, 1)
    groups = []
    for sign, members in groupby(PANELS, key=lambda row: row[1]):
        groups.append(("+".join(folio for folio, _ in members), sign))
    for i in range(len(groups)):
        yield trial("distinct-group", groups, i, 1, allow_repeat=False)
    for i in (1, 3):
        yield trial("two-panels-no-collapse", PANELS, i, 2)
    yield trial("scorpio-one-skip", PANELS, 10, 1, skipped_signs=1)
    yield trial("last-two-panels", PANELS, 10, 2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).with_name("results.csv"))
    args = parser.parse_args()
    rows = list(all_trials())
    with args.output.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for mode in ("single-panel", "distinct-group"):
        internal = [r for r in rows if r["mode"] == mode and r["status"] != "endpoint-unscored"]
        unique = sum(r["status"] == "unique-correct" for r in internal)
        print(f"{mode}: {unique}/{len(internal)} internal masks resolved")


if __name__ == "__main__":
    main()
