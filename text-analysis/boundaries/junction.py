"""Does the end of one token still predict the start of the next when something separates them?

Measures the dependence between the last unit of a token and the first unit of the
following token for five kinds of boundary: a doubtful space, a clear space, a drawing
that interrupts the line, a line break inside a paragraph, and a paragraph break.

Run from the repository root:
    python text-analysis/boundaries/junction.py --output build/junction
Add --inputs DIRECTORY for other copies of ZL3b-n.txt and IT2a-n.txt (hashes are checked).
"""
import argparse
import json
from pathlib import Path

import numpy as np

import ivtff
from common import (CLASSES, SEED, Counter, adjacent, coupling, defaultdict, edge_rows,
                    excess_interval, fmt, language_filter, rate_contrast, write_csv)

ROOT = Path(__file__).resolve().parents[2]
LATIN = ROOT / "inputs" / "latin" / "sections.jsonl"


def by_boundary(edition, rows, reps, draws):
    out = []
    for language in ("all", "A", "B"):
        subset = language_filter(rows, language)
        for cls in CLASSES:
            part = [r for r in subset if r[0] == cls]
            if len(part) < 100:
                continue
            lefts, rights, pages = [r[1] for r in part], [r[2] for r in part], [r[3] for r in part]
            res = coupling(lefts, rights, pages, reps)
            low, high = excess_interval(lefts, rights, pages, draws)
            q = rate_contrast(list(zip(lefts, rights, pages)))
            out.append({
                "edition": edition, "language": language, "boundary": cls, "pairs": len(part),
                "pages": len(set(pages)), "observed_bits": fmt(res["observed"]),
                "shuffled_bits": fmt(res["shuffled"]), "excess_bits": fmt(res["excess"]),
                "excess_low": fmt(low), "excess_high": fmt(high), "monte_carlo_p": fmt(res["p"]),
                "q_after_y": fmt(q["rate_after"], 3), "q_after_other": fmt(q["rate_other"], 3),
                "q_difference": fmt(q["difference"], 3), "q_difference_low": fmt(q["low"], 3),
                "q_difference_high": fmt(q["high"], 3)})
    return out


def matched_gaps(edition, pages, reps, subsamples, seed=SEED):
    """Compare drawing gaps with ordinary spaces in the very same lines.

    A small sample inflates plug-in mutual information, so the ordinary spaces are also
    reduced to the number of drawing gaps before their excess is estimated.
    """
    out = []
    groups = {"all": lambda p: True, "herbal A": lambda p: p.section == "herbal" and p.language == "A",
              "herbal B": lambda p: p.section == "herbal" and p.language == "B"}
    for name, keep in groups.items():
        gap, same, other = [], [], []
        for record in adjacent(pages):
            if record["class"] not in ("gap", "clear") or not keep(record["page"]):
                continue
            row = (ivtff.last_unit(record["left"].text), ivtff.first_unit(record["right"].text),
                   record["page"].name)
            if record["class"] == "gap":
                gap.append(row)
            elif any(t.sep == "-" for t in record["locus"].tokens):
                same.append(row)
            else:
                other.append(row)
        if len(gap) < 100:
            continue
        rng = np.random.default_rng(seed + 11)
        for label, part in (("drawing gap", gap), ("clear space, line has a gap", same),
                            ("clear space, line has no gap", other)):
            res = coupling(*zip(*part), reps=reps)
            q = rate_contrast(part)
            row = {"edition": edition, "group": name, "boundary": label, "pairs": len(part),
                   "excess_bits": fmt(res["excess"]), "monte_carlo_p": fmt(res["p"]),
                   "subsample_size": "", "subsample_excess_mean": "", "subsample_excess_sd": "",
                   "q_after_y": fmt(q["rate_after"], 3), "q_after_other": fmt(q["rate_other"], 3),
                   "q_difference": fmt(q["difference"], 3),
                   "q_difference_low": fmt(q["low"], 3), "q_difference_high": fmt(q["high"], 3)}
            if part is not gap and len(part) > len(gap):
                values = []
                for i in range(subsamples):
                    pick = rng.choice(len(part), len(gap), replace=False)
                    sub = [part[j] for j in pick]
                    values.append(coupling(*zip(*sub), reps=60, seed=seed + 100 + i)["excess"])
                row.update({"subsample_size": len(gap),
                            "subsample_excess_mean": fmt(float(np.mean(values))),
                            "subsample_excess_sd": fmt(float(np.std(values)))})
            out.append(row)
    return out


def pair_table(edition, rows, minimum=40):
    """Observed and expected counts of ending/opening pairs at clear spaces."""
    out = []
    for language in ("A", "B"):
        part = [(r[1], r[2]) for r in language_filter(rows, language) if r[0] == "clear"]
        n = len(part)
        joint = Counter(part)
        left, right = Counter(a for a, _ in part), Counter(b for _, b in part)
        for (a, b), count in joint.items():
            expected = left[a] * right[b] / n
            if expected >= minimum or count >= minimum:
                out.append({"edition": edition, "language": language, "ending": a, "opening": b,
                            "observed": count, "expected": fmt(expected, 1),
                            "ratio": fmt(count / expected, 3)})
    out.sort(key=lambda r: (r["edition"], r["language"], -abs(float(r["ratio"]) - 1) * float(r["expected"])))
    return out


def ending_reach(edition, pages, reps):
    """Does the two-unit ending still predict the next token across a line break?

    The earlier ending study found that -dy / -ey / -ol help predict the following word.
    A grammatical link between neighbours would survive a line break. A habit tied to
    writing two tokens side by side would stop there.
    """
    out = []
    trio = ("dy", "ey", "ol")
    for scope in ("trio -dy/-ey/-ol", "all two-unit endings"):
        rows = defaultdict(list)
        for record in adjacent(pages):
            units = record["left"].units
            if len(units) < 3:
                continue
            ending = "".join(units[-2:])
            if scope.startswith("trio") and ending not in trio:
                continue
            rows[record["class"]].append((ending, record["right"].text, ivtff.first_unit(record["right"].text),
                                          record["page"].name))
        frequent = {w for w, _ in Counter(w for part in rows.values() for _, w, _, _ in part).most_common(8)}
        counts = Counter(e for part in rows.values() for e, _, _, _ in part)
        keep = {e for e, c in counts.items() if c >= 150}
        for cls in ("clear", "line"):
            part = [r for r in rows[cls] if r[0] in keep]
            if len(part) < 100:
                continue
            endings, pages_ = [r[0] for r in part], [r[3] for r in part]
            word = coupling(endings, [r[1] if r[1] in frequent else "OTHER" for r in part], pages_, reps)
            first = coupling(endings, [r[2] for r in part], pages_, reps)
            out.append({"edition": edition, "endings": scope, "boundary": cls, "pairs": len(part),
                        "next_word_excess_bits": fmt(word["excess"]), "next_word_p": fmt(word["p"]),
                        "next_opening_excess_bits": fmt(first["excess"]), "next_opening_p": fmt(first["p"])})
    return out


def latin_control(pages, reps):
    """Pour running Latin prose into the manuscript's own lines and drawing gaps.

    A text that existed before it was laid out cannot know where lines and drawings
    fall, so its coupling is the same at every kind of boundary. De pictura fills a
    little over a third of the template and is never reused. Its coupling is weak, so
    the small classes are noisy; the displacement test below is the sharper control.
    """
    words = []
    with LATIN.open(encoding="utf-8") as stream:
        for line in stream:
            record = json.loads(line)
            if record["work"] == "De pictura":
                words.extend(record["words"].split())
    rows, cursor, previous = [], 0, None
    for page in pages:
        for locus in page.loci:
            if locus.kind not in ("P0", "P1") or not locus.tokens:
                continue
            if cursor + len(locus.tokens) > len(words):
                break
            line = [(words[cursor + i], t.sep) for i, t in enumerate(locus.tokens)]
            cursor += len(line)
            if previous is not None and previous[0] == page.name:
                cls = "para" if locus.tokens[0].para_start else "line"
                rows.append((cls, previous[1][-1][0], line[0][0], page.name))
            for (a, _), (b, sep) in zip(line, line[1:]):
                rows.append(({",": "narrow", ".": "clear", "-": "gap"}[sep], a, b, page.name))
            previous = (page.name, line)
    out = []
    for cls in CLASSES:
        part = [r for r in rows if r[0] == cls]
        if len(part) < 100:
            continue
        res = coupling([r[1][-1] for r in part], [r[2][0] for r in part], [r[3] for r in part], reps)
        out.append({"text": "De pictura", "words_used": cursor, "boundary": cls, "pairs": len(part),
                    "excess_bits": fmt(res["excess"]), "monte_carlo_p": fmt(res["p"])})
    return out


def displacement(edition, pages, draws, seed=SEED):
    """Keep every page's token sequence and slide its layout along it.

    Each page's list of boundaries (spaces, drawing gaps, line and paragraph breaks) is
    rotated by a random offset, so every boundary lands on a different pair of
    neighbours while the page keeps its words, their order and its number of
    boundaries of each kind. If the word sequence did not depend on the layout, the real
    arrangement would look like one of these. The statistic is the plug-in mutual
    information of each class, whose sample-size bias is the same in every arrangement.
    """
    sequences = []
    for page in pages:
        tokens, classes, previous = [], [], None
        for locus in page.loci:
            if locus.kind not in ("P0", "P1") or not locus.tokens:
                continue
            for i, token in enumerate(locus.tokens):
                if tokens:
                    if i:
                        classes.append({",": "narrow", ".": "clear", "-": "gap"}[token.sep])
                    else:
                        classes.append("para" if token.para_start or previous.para_end else "line")
                tokens.append(token)
                previous = token
        if len(tokens) > 20:
            edges = [(ivtff.last_unit(t.text), ivtff.first_unit(t.text), t.clean) for t in tokens]
            sequences.append((edges, classes))

    def measure(offsets):
        rows = defaultdict(list)
        for (edges, classes), offset in zip(sequences, offsets):
            n = len(classes)
            for i in range(n):
                left, right = edges[i], edges[i + 1]
                if left[2] and right[2]:
                    rows[classes[(i + offset) % n]].append((left[0], right[1]))
        result = {}
        for cls, part in rows.items():
            joint = Counter(part)
            total = len(part)
            a, b = Counter(x for x, _ in part), Counter(y for _, y in part)
            result[cls] = sum(c / total * np.log2(c * total / (a[x] * b[y])) for (x, y), c in joint.items())
        return result

    real = measure([0] * len(sequences))
    rng = np.random.default_rng(seed + 23)
    shifted = defaultdict(list)
    for _ in range(draws):
        offsets = [int(rng.integers(1, len(classes))) for _, classes in sequences]
        for cls, value in measure(offsets).items():
            shifted[cls].append(value)
    out = []
    for cls in CLASSES:
        if cls not in real:
            continue
        values = np.array(shifted[cls])
        out.append({"edition": edition, "boundary": cls, "real_layout_bits": fmt(real[cls]),
                    "displaced_mean_bits": fmt(float(values.mean())),
                    "displaced_low": fmt(float(np.percentile(values, 2.5))),
                    "displaced_high": fmt(float(np.percentile(values, 97.5))),
                    "displaced_at_or_below_real": int((values <= real[cls]).sum()),
                    "displaced_at_or_above_real": int((values >= real[cls]).sum()), "draws": draws})
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--reps", type=int, default=500)
    parser.add_argument("--draws", type=int, default=200)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    boundary, matched, pairs, endings, displaced = [], [], [], [], []
    for edition in ("ZL", "IT"):
        pages = ivtff.load(edition, args.inputs)
        rows = edge_rows(pages)
        boundary += by_boundary(edition, rows, args.reps, args.draws)
        matched += matched_gaps(edition, pages, args.reps, 40)
        pairs += pair_table(edition, rows)
        endings += ending_reach(edition, pages, args.reps)
        displaced += displacement(edition, pages, 2 * args.draws)
    write_csv(args.output / "layout-displacement.csv", displaced)
    write_csv(args.output / "junction-by-boundary.csv", boundary)
    write_csv(args.output / "junction-gap-matched.csv", matched)
    write_csv(args.output / "junction-pairs.csv", pairs)
    write_csv(args.output / "ending-reach.csv", endings)
    write_csv(args.output / "junction-latin-control.csv",
              latin_control(ivtff.load("ZL", args.inputs), args.reps))
    for row in boundary:
        if row["language"] == "all":
            print(f"{row['edition']} {row['boundary']:6s} pairs {row['pairs']:6d} "
                  f"excess {row['excess_bits']} [{row['excess_low']}, {row['excess_high']}] "
                  f"p {row['monte_carlo_p']}  q after y {row['q_after_y']} vs {row['q_after_other']}")


if __name__ == "__main__":
    main()
