"""Count disputed word divisions that have an agreed space with the same flanking glyphs.

Both transliterations read the same lines of Beinecke MS 408. Where their de-spaced
EVA strings are identical, every place at which either edition writes a separator is
a candidate cut. This program classifies those cuts, counts exact-pair controls at
five levels of locality and freezes a queue of matched sets for an ink measurement.
It reads no rectangle and no width. Design: research/protocols/matched-pairs.md

Run from the repository root:
    python text-analysis/boundaries/matched-pairs/census.py --output build/matched-pairs
"""
import argparse
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import ivtff  # noqa: E402

PARAGRAPH = ("P0", "P1")
TYPES = {(".", ","): "IT space, ZL doubtful", (".", "joined"): "IT space, ZL joined",
         ("joined", ","): "IT joined, ZL doubtful", ("joined", "."): "IT joined, ZL space"}
TIERS = ("line", "line_band", "page", "page_band", "hand_section", "hand", "any")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def half(leaf):
    """Fixed split of whole leaves into a pilot and a validation half."""
    return "pilot" if int(digest("matched-pairs|" + leaf)[:2], 16) % 2 == 0 else "validation"


def stream(locus):
    """De-spaced glyph string, separator before each offset, token at each character."""
    text, seps, owner = "", {}, []
    for token in locus.tokens:
        if text:
            seps[len(text)] = token.sep
        owner.extend([token] * len(token.text))
        text += token.text
    return text, seps, owner


def units(text):
    return ivtff.UNIT.findall(text)


def load(inputs=None):
    return {e: {p.name: p for p in ivtff.load(e, inputs)} for e in ("IT", "ZL")}


def inventory(inputs=None, editions=None):
    """Every eligible cut on lines whose IT and ZL glyph strings are identical."""
    editions = editions or load(inputs)
    cuts, lines = [], Counter()
    for name, zl_page in editions["ZL"].items():
        it_page = editions["IT"].get(name)
        if it_page is None:
            continue
        it_loci = {l.number: l for l in it_page.loci}
        order = 0
        for zl in zl_page.loci:
            it = it_loci.get(zl.number)
            if zl.kind not in PARAGRAPH or it is None or it.kind not in PARAGRAPH:
                continue
            a, it_seps, it_owner = stream(it)
            b, zl_seps, zl_owner = stream(zl)
            if not a or a != b:
                lines["different or empty"] += 1
                continue
            lines["identical"] += 1
            order += 1
            for cut in sorted(set(it_seps) | set(zl_seps)):
                pair = (it_seps.get(cut, "joined"), zl_seps.get(cut, "joined"))
                if "-" in pair:
                    continue
                touching = (it_owner[cut - 1], it_owner[cut], zl_owner[cut - 1], zl_owner[cut])
                if not all(t.clean for t in touching):
                    continue
                left, right = units(a[:cut]), units(a[cut:])
                if not left or not right or "".join(left) != a[:cut]:
                    continue
                if pair == (".", "."):
                    kind = "agreed space"
                elif pair in TYPES:
                    kind = TYPES[pair]
                else:
                    continue
                cuts.append(dict(
                    id=f"{name}.{zl.number}:{cut}", page=name, locus=zl.number, line_order=order,
                    leaf=zl_page.leaf, quire=zl_page.quire, hand=zl.hand or "?", section=zl_page.section,
                    cut=cut, line_chars=len(a), band=min(2, 3 * cut // len(a)), it=pair[0], zl=pair[1],
                    kind=kind, left_unit=left[-1], right_unit=right[0], half=half(zl_page.leaf),
                    it_left=it_owner[cut - 1], it_right=it_owner[cut]))
    return cuts, lines


def census(cuts):
    agreed = [c for c in cuts if c["kind"] == "agreed space"]
    index = defaultdict(list)
    for c in agreed:
        index[c["left_unit"], c["right_unit"]].append(c)
    disputes = []
    for d in (c for c in cuts if c["kind"] != "agreed space"):
        pool = index[d["left_unit"], d["right_unit"]]
        same = {
            "line": [c for c in pool if c["page"] == d["page"] and c["locus"] == d["locus"]],
            "page": [c for c in pool if c["page"] == d["page"]],
            "hand_section": [c for c in pool if c["hand"] == d["hand"] and c["section"] == d["section"]],
            "hand": [c for c in pool if c["hand"] == d["hand"]],
            "any": pool}
        same["line_band"] = [c for c in same["line"] if c["band"] == d["band"]]
        same["page_band"] = [c for c in same["page"] if c["band"] == d["band"]]
        d = dict(d, **{"n_" + t: len(same[t]) for t in TIERS})
        if same["page"]:
            pick = min(same["page"], key=lambda c: (abs(c["line_order"] - d["line_order"]),
                                                     abs(c["cut"] / c["line_chars"] - d["cut"] / d["line_chars"]),
                                                     digest(d["id"] + "|" + c["id"])))
            d["control"] = pick
        disputes.append(d)
    return disputes


def coverage(disputes):
    rows = []
    groups = [("all", disputes)]
    groups += [(t, [d for d in disputes if d["kind"] == t]) for t in TYPES.values()]
    groups += [(f"hand {h}", [d for d in disputes if d["hand"] == h])
               for h in sorted({d["hand"] for d in disputes})]
    for scope, part in groups:
        if not part:
            continue
        row = dict(scope=scope, disputes=len(part), leaves=len({d["leaf"] for d in part}))
        for t in TIERS:
            row["with_" + t] = sum(d["n_" + t] > 0 for d in part)
        rows.append(row)
    return rows


DISPUTE_FIELDS = ("id", "page", "locus", "leaf", "quire", "hand", "section", "cut", "line_chars", "band",
                  "it", "zl", "kind", "left_unit", "right_unit", "half") + tuple("n_" + t for t in TIERS)


def queue(disputes):
    rows = []
    for d in disputes:
        c = d.get("control")
        if c is None:
            continue
        rows.append(dict(dispute=d["id"], control=c["id"], page=d["page"], hand=d["hand"], section=d["section"],
                         pair=f"{d['left_unit']}|{d['right_unit']}", kind=d["kind"], half=d["half"],
                         line_distance=abs(c["line_order"] - d["line_order"]),
                         same_band=int(c["band"] == d["band"]),
                         order=digest("queue|" + d["id"])[:12]))
    rows.sort(key=lambda r: (r["half"], r["hand"], r["order"]))
    return rows


def write(path, rows, fields=None):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=fields or list(rows[0]), extrasaction="ignore",
                                lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    cuts, lines = inventory(args.inputs)
    disputes = census(cuts)
    write(args.output / "disputes.csv", disputes, DISPUTE_FIELDS)
    write(args.output / "coverage.csv", coverage(disputes))
    write(args.output / "queue.csv", queue(disputes))
    kinds = Counter(c["kind"] for c in cuts)
    print(f"lines: {dict(lines)}")
    print(f"cuts: {dict(kinds)}")
    for row in coverage(disputes)[:5]:
        print(row)


if __name__ == "__main__":
    main()
