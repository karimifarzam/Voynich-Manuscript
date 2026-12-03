"""Construct a deterministic fictional word sequence and keep a donor trail for every token."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import random
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff  # noqa: E402


BANKS = {
    2: (10, 14),
    8: (55, 66),
    12: (70, 73),
    16: (89, 95),
    18: (94, 100),
    20: (106, 113),
}
COUNTS = {
    "plant": [6, 6, 5, 6, 5, 6, 5],
    "prose": [7] * 15,
    "star": [7] * 16,
    "wheel": [1] * 30,
    "specimen": [5, 5, 5, 1, 1, 1, 1, 1, 1],
}
# Vary group lengths and placing without inferring a layout from the absent surfaces.
SHORT = {
    "f64v": [4, 3, 4, 3, 3],
    "f63v": [5] * 6,
    "f61r": [7] * 17,
    "f92r": [6] * 13,
    "f109v": [7] * 15,
    "f110v": [7] * 14,
    "f110r": [7] * 18,
}


def table(path, delimiter=","):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def save(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=rows[0], delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def rendered(s):
    # Landini's EVA reference table p.4, ch uses a lower-case c, sh an upper-case S.
    return re.sub(r"c([kfpt])h", lambda m: "c" + m[1].upper() + "h", s).replace(
        "sh", "Sh"
    )


def donors(pages, q):
    lo, hi = BANKS[q]
    out = defaultdict(list)
    for page in pages:
        number = re.match(r"f(\d+)", page.name)
        if not number:
            continue
        leaf = int(number[1])
        if not lo <= leaf <= hi:
            continue
        for locus in page.loci:
            if locus.kind in ("P0", "P1"):
                key = "paragraph"
            elif locus.kind == "Lz":
                key = "zodiac label"
            elif locus.kind in ("Lf", "Lc"):
                key = "fragment or jar label"
            else:
                continue
            for slot, t in enumerate(locus.tokens):
                if t.clean and len(t.text) <= 14:
                    out[key].append((t.text, locus.ident, slot))
    return out


def recombine(bank, known, rng):
    # Join a genuine local prefix and suffix where the same internal EVA unit
    # occurs in both donors. No source-word meaning is assigned to either part.
    for _ in range(50000):
        a, b = rng.choice(bank), rng.choice(bank)
        x, y = ivtff.UNIT.findall(a[0]), ivtff.UNIT.findall(b[0])
        joins = [
            (i, j)
            for i in range(1, len(x) - 1)
            for j in range(1, len(y) - 1)
            if x[i] == y[j]
        ]
        if not joins:
            continue
        i, j = rng.choice(joins)
        result = x[: i + 1] + y[j + 1 :]
        form = "".join(result)
        if (
            3 <= len(result) <= 10
            and form not in known
            and ivtff.UNIT.findall(form) == result
        ):
            return form, a, b, x[i], i, j
    raise ValueError("No novel recombination found")


def assemble():
    designs = table(HERE / "design.tsv", "\t")
    losses = {r["folio_side"]: r for r in table(HERE.parent / "losses/losses.csv")}
    assert len(designs) == 28 and {r["side"] for r in designs} == set(losses)
    pages = ivtff.load("ZL")
    editions = pages + ivtff.load("IT")
    known = {t.text for p in editions for locus in p.loci for t in locus.tokens}
    attested_lines = {
        tuple(t.text for t in locus.tokens) for p in editions for locus in p.loci
    }
    lines, words = [], []
    memory = set()
    for design in designs:
        side, mode = design["side"], design["mode"]
        q = int(losses[side]["quire"])
        seed = int.from_bytes(
            sha256(("MS408-lost-sides-v1|" + side).encode()).digest()[:8], "big"
        )
        rng = random.Random(seed)
        local = donors(pages, q)
        counts = SHORT.get(side, COUNTS[mode])
        created_line = 1 if mode != "wheel" else 7
        for li, n in enumerate(counts, 1):
            key = (
                "zodiac label"
                if mode == "wheel"
                else "fragment or jar label"
                if mode == "specimen" and li > 3
                else "paragraph"
            )
            bank = local[key]
            while True:
                picks = [rng.choice(bank) for _ in range(n)]
                body = [p[0] for p in picks]
                novel = None
                if li == created_line:
                    novel = recombine(bank, known | memory, rng)
                    body[n // 2] = novel[0]
                if n == 1 or tuple(body) not in attested_lines:
                    break
            if novel:
                memory.add(novel[0])
            for pos, (w, loc, i) in enumerate(picks):
                fresh = bool(novel and pos == n // 2)
                if fresh:
                    new, a, b, join, ia, ib = novel
                    w, loc, i = a
                words.append(
                    dict(
                        side=side,
                        line=li,
                        slot=pos + 1,
                        eva=body[pos],
                        status="new splice" if fresh else "attested donor",
                        local_register=key,
                        donor_one=w,
                        locus_one=loc,
                        slot_one=i,
                        donor_two=b[0] if fresh else "",
                        locus_two=b[1] if fresh else "",
                        slot_two=b[2] if fresh else "",
                        shared_unit=join if fresh else "",
                        unit_index_one=ia if fresh else "",
                        unit_index_two=ib if fresh else "",
                    )
                )
            lines.append(
                dict(
                    side=side,
                    line=li,
                    register=key,
                    seed=seed,
                    eva=" ".join(body),
                    typographic_input=rendered(" ".join(body)),
                )
            )
    assert len(memory) == 28 and not memory & known
    save(HERE / "transcripts.tsv", lines)
    save(HERE / "word-sources.tsv", words)
    return designs, losses, lines, words


if __name__ == "__main__":
    _, _, lines, words = assemble()
    print(
        f"{len(lines)} sample lines/labels, {len(words)} tokens, 28 fabricated word types"
    )
