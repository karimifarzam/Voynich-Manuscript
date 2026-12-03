"""Check a proposed numerical reading of the two radial designs on the Rosettes foldout."""

import argparse
import csv
import itertools
import math
import re
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
from boundaries import ivtff

# Genesis 1:1–3, consonants, ending at the third occurrence of Elohim.
GENESIS = "בראשית ברא אלהים את השמים ואת הארץ והארץ היתה תהו ובהו וחשך על פני תהום ורוח אלהים מרחפת על פני המים ויאמר אלהים".split()
MARKER = "אלהים"


def polar_rows():
    with Image.open(ROOT / "folios/wheels/rosettes-map.jpg") as img:
        assert img.size == (900, 826)
        for name, centre in (("R4", (499, 147)), ("R6", (480, 671))):
            for radius in (28, 29, 30, 31):
                angles = []
                for degrees in range(360):
                    angle = math.radians(degrees - 90)
                    x = round(centre[0] + radius * math.cos(angle))
                    y = round(centre[1] + radius * math.sin(angle))
                    r, g, b = img.getpixel((x, y))
                    angles.append(b - r > 5 and g - r > 5)
                starts = [k for k in range(360) if angles[k] and not angles[k - 1]]
                yield (name, *centre, radius, len(starts), " ".join(map(str, starts)))


def word_rows(locus, gaps):
    """Read all comma choices. Set a barrier before the next word at each drawing gap."""
    words, barriers = [], set()
    choices = iter(gaps)
    for token in locus.tokens:
        word = token.text if token.clean else None
        if token.sep == "-":
            barriers.add(len(words))
        if token.sep == "," and not next(choices):
            if words[-1] is None or word is None:
                words[-1] = None
            else:
                words[-1] += word
        else:
            words.append(word)
    return words, barriers


def candidates(words, barriers, stride1, stride2):
    length = len(words)
    span = stride1 + stride2
    if length <= span:
        return
    for direction in (1, -1):
        for i in range(length):
            indices = [(i + direction * k) % length for k in range(span + 1)]
            chosen = [words[indices[k]] for k in (0, stride1, span)]
            known = [w for w in chosen if w is not None]
            if len(set(known)) > 1:
                continue
            crossed = set(indices[1:] if direction == 1 else indices[:-1]) & barriers
            yield direction, i, any(w is None for w in chosen), bool(crossed)


def text_rows(edition):
    raw = ivtff.read_bytes(ivtff.EDITIONS[edition])
    needed = [i for i, word in enumerate(GENESIS) if word == MARKER]
    strides = (needed[1] - needed[0], needed[2] - needed[1])
    assert strides == (14, 6)
    # Plant the source in an arbitrary rotated perimeter. Only endpoints must match.
    assert (1, needed[0], False, False) in list(candidates(GENESIS, set(), *strides))
    for p in ivtff.parse(raw):
        if p.name != "fRos":
            continue
        for line in p.loci:
            if line.number not in (20, 122):
                continue
            number = sum(t.sep == "," for t in line.tokens)
            result = {"without drawing gaps": [0, 0], "allow crossing gaps": [0, 0]}
            for mask in itertools.product((False, True), repeat=number):
                words, barriers = word_rows(line, mask)
                for _, _, uncertain, crossed in candidates(words, barriers, *strides):
                    result["allow crossing gaps"][int(uncertain)] += 1
                    if not crossed:
                        result["without drawing gaps"][int(uncertain)] += 1
            for policy, (definite, tentative) in result.items():
                yield (
                    edition,
                    line.ident,
                    number,
                    2**number,
                    policy,
                    definite,
                    tentative,
                )


def write(path, header, rows):
    with path.open("w", encoding="utf8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    out = p.parse_args().output
    out.mkdir(parents=True, exist_ok=True)
    write(
        out / "rays.csv",
        [
            "roundel",
            "centre_x",
            "centre_y",
            "radius_px",
            "blue_sectors",
            "starts_clockwise_degrees",
        ],
        polar_rows(),
    )
    write(
        out / "perimeter.csv",
        [
            "edition",
            "locus",
            "uncertain_spaces",
            "spacing_combinations",
            "drawing_gaps",
            "exact_matches",
            "possible_with_unknown_endpoints",
        ],
        itertools.chain(text_rows("ZL"), text_rows("IT")),
    )
