"""Stars and framing in Quire 20. Run with Python 3.10+, no packages required.

python entries.py --inputs DIRECTORY --output DIRECTORY
If --inputs is omitted, use the checksummed text-analysis/corpus/analyze.py download.
Both input transcriptions: https://www.voynich.nu/data/
"""
import argparse
import csv
import itertools
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corpus"))
from analyze import read_source

LINE = re.compile(r"^<(f(10[3-8]|11[1-6])[rv])\.(\d+),([^>])P(\w)>\s+(.+)$")
TRAIN = {103, 105, 107, 112, 114, 116}  # every other sheet in current nesting


def rows_for(raw):
    rows = []
    star = ""
    for line in raw.splitlines():
        if re.match(r"^# (?:Dark|Light)(?:ish)? star\b", line, re.I):
            star = line[2:]
        if line.startswith("<") and "." not in line.split(">", 1)[0]:
            star = ""
        m = LINE.fullmatch(line)
        if not m or m[1] == "f116v" or m[4] == "!":
            continue
        data = m[6]
        stripped = re.sub(r"<[^>]*>", "", data.replace("<->", ".").replace("<~>", "."))
        slots = [w if re.fullmatch("[a-z]+", w) else None
                 for w in re.split(r"[.,\s]+", stripped) if w]
        rows.append(dict(panel=m[1], leaf=int(m[2]), locus=m[1] + "." + m[3], words=slots,
                         start="<%>" in data, end="<$>" in data, star=star))
        star = ""
    return rows


def mark(description):
    if not description.startswith("Light star,") or "dotted?" in description:
        return "?"
    return "D" if "dotted" in description else "P"


def write_rows(output, name, rows):
    with (output / name).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def stars(rows, output):
    out = []
    for panel, group in itertools.groupby(rows, key=lambda r: r["panel"]):
        stars = [mark(r["star"]) for r in group if r["star"]]
        pairs = [(x, y) for x, y in zip(stars, stars[1:]) if "?" not in (x, y)]
        n = len(stars) - stars.count("?")
        expected = len(pairs) * 2 * stars.count("D") * stars.count("P") / (n * (n - 1)) if n > 1 else 0
        out.append(dict(panel=panel, annotations="".join(stars), annotated=len(stars),
                        evaluable_adjacent=len(pairs), switched=sum(x != y for x, y in pairs),
                        expected_switches_within_panel_null=round(expected, 6)))
    write_rows(output, "star-sequences.csv", out)
    out = [dict(locus=r["locus"], paragraph_start=int(r["start"]), paragraph_end=int(r["end"]),
                star_description=r["star"], star_class=mark(r["star"]) if r["star"] else "")
           for r in rows]
    write_rows(output, "star-line-register.csv", out)


def exact_phrases(rows, edition):
    summaries, repeats = [], []
    for edge in ("start", "end"):
        for length in (1, 2, 3):
            forms = defaultdict(list)
            for r in rows:
                if r[edge]:
                    phrase = r["words"][:length] if edge == "start" else r["words"][-length:]
                    if len(phrase) == length and all(phrase):
                        forms[" ".join(phrase)].append(r["locus"])
            summaries.append(dict(edition=edition, edge=edge, tokens=length,
                                  usable=sum(map(len, forms.values())), distinct=len(forms)))
            if length >= 2:
                for phrase, loci in forms.items():
                    if len(loci) > 1:
                        repeats.append(dict(edition=edition, edge=edge, tokens=length,
                                            phrase=phrase, loci=" ".join(loci)))
    return summaries, repeats


def strata(rows, suffix, adjustment):
    groups = defaultdict(list)
    for r in rows:
        w = r["words"]
        if w and w[-1]:
            length = len(w)
            group = 0 if adjustment == "page" else (length - 1) // 3 if adjustment == "page_len_bin3" else length
            groups[r["panel"], group].append((r["end"], w[-1].endswith(suffix)))
    return [g for g in groups.values() if 0 < sum(end for end, hit in g) < len(g)]


def convolve(left, right):
    out = [0.] * (len(left) + len(right) - 1)
    for i, x in enumerate(left):
        for j, y in enumerate(right):
            out[i + j] += x * y
    return out


def conditional_result(groups):
    dist, obs, expected, var = [1.], 0, 0, 0
    totals = Counter()
    for g in groups:
        totals.update(g)
        N, n, K = len(g), sum(end for end, hit in g), sum(hit for end, hit in g)
        obs += sum(end and hit for end, hit in g)
        expected += n * K / N
        var += n * (N - n) * K * (N - K) / (N ** 2 * (N - 1))
        pmf = [math.comb(K, i) * math.comb(N-K, n-i) / math.comb(N, n)
               if 0 <= n-i <= N-K else 0. for i in range(min(n, K)+1)]
        dist = convolve(dist, pmf)
    return dict(end_hit=totals[True, True], end_total=sum(totals[True, x] for x in (True, False)),
                other_hit=totals[False, True], other_total=sum(totals[False, x] for x in (True, False)),
                strata=len(groups), score=(obs-expected)/math.sqrt(var) if var else 0,
                p_one_sided=sum(dist[obs:]))


def examine_suffix(rows, editions, output):
    training = [r for r in rows if r["leaf"] in TRAIN]
    candidates = defaultdict(list)
    for r in training:
        if r["end"] and r["words"] and (last := r["words"][-1]):
            for n in (2, 3):
                if len(last) >= n:
                    candidates[last[-n:]].append(r)
    ranked = []
    for suffix, hits in candidates.items():
        if len(hits) >= 5 and len({r["leaf"] for r in hits}) >= 3:
            ranked.append(dict(suffix=suffix, **conditional_result(strata(training, suffix, "page"))))
    ranked.sort(key=lambda r: (-r["score"], r["suffix"]))
    write_rows(output, "suffix-discovery.csv", ranked)
    selected = ranked[0]["suffix"]
    out = []
    for edition, lines in editions.items():
        for fold in ("discovery", "held_out"):
            subset = [r for r in lines if (r["leaf"] in TRAIN) == (fold == "discovery")]
            for adjustment in ("page", "page_len_bin3", "page_len_exact"):
                result = conditional_result(strata(subset, selected, adjustment))
                out.append(dict(edition=edition, fold=fold, selected_suffix=selected,
                                adjustment=adjustment, **result))
    write_rows(output, "suffix-tests.csv", out)


def angle(words):
    counts = Counter(w for w in words if w)
    length = math.sqrt(sum(n * n for n in counts.values()))
    return {w: n / length for w, n in counts.items()} if length else {}


def dot_morphology(rows, output):
    """Does held-out entry vocabulary rank dotted above plain on the same panel?"""
    entries = defaultdict(list)
    active = []
    for r in rows:
        if r["start"]:
            active = []
        active.append(r)
        if r["end"]:
            head = active[0]
            if (head["start"] and head["star"] and mark(head["star"]) != "?"
                    and not any(line["star"] for line in active[1:])
                    and "companion" not in head["star"]):
                words = [w for line in active for w in line["words"]]
                profile = angle(words[1:-1])
                if profile:
                    entries[head["panel"]].append((head, mark(head["star"]), profile))
            active = []
    direction = Counter()
    out = []
    for panel, group in entries.items():
        if group[0][0]["leaf"] not in TRAIN:
            continue
        sizes = Counter(label for _, label, _ in group)
        if sizes["D"] and sizes["P"]:
            for _, label, profile in group:
                for w, weight in profile.items():
                    direction[w] += weight * (1 if label == "D" else -1) / sizes[label]
    for panel, group in entries.items():
        if group[0][0]["leaf"] in TRAIN:
            continue
        scores = defaultdict(list)
        for _, label, profile in group:
            scores[label].append(sum(weight * direction[word] for word, weight in profile.items()))
        if scores["D"] and scores["P"]:
            pairs = list(itertools.product(scores["D"], scores["P"]))
            wins = sum(1 if d > p else .5 if d == p else 0 for d, p in pairs)
            out.append(dict(panel=panel, dotted=len(scores["D"]), plain=len(scores["P"]),
                            within_panel_comparisons=len(pairs), dotted_ranked_higher=wins))
    write_rows(output, "dot-vocabulary-holdout.csv", out)
    wins = sum(r["dotted_ranked_higher"] for r in out)
    total = sum(r["within_panel_comparisons"] for r in out)
    observed = abs(wins - total/2)
    differences = [r["dotted_ranked_higher"] - r["within_panel_comparisons"]/2 for r in out]
    p = sum(abs(sum(sign * v for sign, v in zip(s, differences))) >= observed - 1e-10
            for s in itertools.product((-1, 1), repeat=len(out))) / 2**len(out)
    print(f"Dotted-vs-plain vocabulary: {wins}/{total} same-page comparisons, {len(out)} test panels; two-sided page phase permutation p={p:.6f}")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs", type=Path)
    ap.add_argument("--output", type=Path, default=Path("."))
    args = ap.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    editions = {name: rows_for(read_source(name, args.inputs)) for name in ("ZL3b-n.txt", "IT2a-n.txt")}
    all_summary, all_repeats = [], []
    for edition, lines in editions.items():
        summary, repeats = exact_phrases(lines, edition)
        all_summary.extend(summary)
        all_repeats.extend(repeats)
    write_rows(args.output, "framing-phrases.csv", all_summary)
    write_rows(args.output, "repeated-framing-phrases.csv", all_repeats)
    rows = editions["ZL3b-n.txt"]
    stars(rows, args.output)
    examine_suffix(rows, editions, args.output)
    dot_morphology(rows, args.output)


if __name__ == "__main__":
    main()
