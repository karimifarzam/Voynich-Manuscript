"""Run planted line-width controls and independently reconstruct the archived odd-quire rows."""

import argparse
import csv
import hashlib
import itertools
import math
from collections import Counter, defaultdict
from pathlib import Path

import compare
import distance
import ivtff


HERE = Path(__file__).resolve().parent


def fixture(gaps):
    words = "oy qy qor ar or od al od ol or".split()
    tokens = [ivtff.Token(w, "." if i else "^", "", i) for i, w in enumerate(words)]
    line = ivtff.Locus("fixture", 1, "+", "P0", tokens)
    boxes = []
    x = 0
    for i, word in enumerate(words):
        if i:
            x += 6 + gaps[i - 1]
        boxes.append((word, x, 0, 6, 6))
    return line, {id(t): b for t, b in zip(tokens, boxes)}, {id(b): i for i, b in enumerate(boxes)}


def synthetic():
    gaps = [-6, 0, 9, 24, 9, 9, 9, 12, 30]
    for reversed_widths in (False, True):
        widths = [24 - w for w in gaps] if reversed_widths else gaps
        line, located, order = fixture(widths)
        candidates = list(compare.junctions(line, located, order))
        assert [row.width for row in candidates] == widths
        for internal, golden in ((False, (1, 9)), (True, (2, 4))):
            tight, wide = compare.select(line, candidates, internal)
            assert (tight.index, wide.index) == (golden[::-1] if reversed_widths else golden)
            sign = int((tight.end, tight.start) == ("y", "q")) - int(
                (wide.end, wide.start) == ("y", "q")
            )
            assert sign == (-1 if reversed_widths else 1)

    # Reject overlaps even when they carry the two most extreme widths.
    line, located, order = fixture([0, 30, 9, 9, 9, 9, 9, 9, 9])
    tight, wide = compare.select(line, list(compare.junctions(line, located, order)), False)
    assert wide.index == 2 and tight.index >= 4

    # A doubtful space, unreadable token, out-of-range width and a skipped
    # geometry record independently prevent otherwise admissible candidates.
    line, located, order = fixture([0, 3, 9, 9, 9, 33, 9, 9, 9])
    line.tokens[2].sep = ","
    line.tokens[4].flags = "u"
    for i in range(8, len(line.tokens)):
        order[id(located[id(line.tokens[i])])] += 1
    retained = [row.index for row in compare.junctions(line, located, order)]
    assert retained == [1, 3, 7, 9]


def real_junctions(line, located, sequence):
    """Return absolute positions, widths and words using indices, independent of Junction."""
    found = {}
    for i in range(1, len(line.tokens)):
        left, right = line.tokens[i - 1 : i + 1]
        if not (left.clean and right.clean and right.sep == "."):
            continue
        a, b = located.get(id(left)), located.get(id(right))
        if a is None or b is None or sequence[id(a)] + 1 != sequence[id(b)]:
            continue
        width = b[1] - (a[1] + a[3])
        if -6 <= width <= 30:
            found[i] = (width, left.text, right.text)
    return found


def best_indices(line, found, internal):
    n = len(line.tokens)
    candidates = []
    for i in found:
        for j in found:
            if j <= i + 1 or found[i][0] == found[j][0]:
                continue
            if internal and (i < 2 or j > n - 2 or (i <= n // 2) != (j <= n // 2)):
                continue
            tie = hashlib.sha256(f"lw1|{line.ident}|{i}|{j}".encode()).digest()
            candidates.append((-abs(found[i][0] - found[j][0]), tie, i, j))
    if candidates:
        _, _, i, j = min(candidates)
        return (i, j) if found[i][0] < found[j][0] else (j, i)
    return None


def edge(row):
    return ivtff.UNIT.findall(row[1])[-1], ivtff.UNIT.findall(row[2])[0]


def make_scores(training):
    left, right = Counter(), Counter()
    for (a, b), count in training.items():
        left[a] += count
        right[b] += count
    total = sum(training.values())

    def value(a, b):
        margin = left[a] * right[b]
        return math.log2((training[a, b] + 1) / (margin / total + 1)) if margin else 0.0

    return value


def read(filename):
    with (HERE / filename).open(encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def marginal_benchmark(positions, score):
    """Expected trained score after independently reassigning starts within each panel and side."""
    total = 0
    for group in positions.values():
        endings = Counter(a for a, _ in group)
        starts = Counter(b for _, b in group)
        total += sum(count_a * count_b * score(a, b)
                     for a, count_a in endings.items() for b, count_b in starts.items()) / len(group)
    return total / sum(map(len, positions.values()))


def verify_edition(edition, pages, boxes, archived, uncertainty):
    located, _ = distance.align(pages, boxes)
    training = Counter()
    actual = {}
    for page in pages:
        if page.name not in boxes or len(page.quire) != 1:
            continue
        order = {id(b): i for i, b in enumerate(boxes[page.name])}
        q = ord(page.quire) - 64
        for line in page.loci:
            if line.kind not in ("P0", "P1"):
                continue
            found = real_junctions(line, located, order)
            if q % 2 == 0:
                training.update(edge(row) for row in found.values())
                continue
            for rule in ("all eligible", "same half, internal"):
                selected = best_indices(line, found, rule != "all eligible")
                if selected:
                    i, j = selected
                    actual[rule, line.ident] = (i, j, found[i], found[j], q)

    stored = {(r["selection"], r["locus"]): r for r in archived if r["edition"] == edition}
    assert len(stored) == sum(r["edition"] == edition for r in archived)
    assert stored.keys() == actual.keys()
    score = make_scores(training)
    effects = defaultdict(lambda: defaultdict(list))
    margins = defaultdict(lambda: defaultdict(list))
    for (rule, locus), (i, j, tight, wide, q) in actual.items():
        row = stored[rule, locus]
        assert q == int(row["quire"])
        a, b = edge(tight), edge(wide)
        effect_yq = int(a == ("y", "q")) - int(b == ("y", "q"))
        effects[rule][q].append((effect_yq * 100, score(*a) - score(*b)))
        for key, idx, obs, ab in (("tight", i, tight, a), ("wide", j, wide, b)):
            width, left, right = obs
            margins[rule, key][locus.split(".")[0]].append(ab)
            assert (int(row[key + "_right_index"]), int(row[key + "_gap"])) == (idx, width)
            assert (row[key + "_left"], row[key + "_right"]) == (left, right)
            assert int(row[key + "_yq"]) == int(ab == ("y", "q"))
            assert abs(float(row[key + "_training_score"]) - score(*ab)) <= 0.00000051

    for row in uncertainty:
        if row["edition"] != edition:
            continue
        data = effects[row["selection"]]
        col = 0 if row["measure"].startswith("yq difference") else 1
        sums = [sum(e[col] for e in data[q]) for q in sorted(data)]
        target = sum(sums)
        n = sum(len(obs) for obs in data.values())
        assert abs(float(row["observed"]) - target / n) <= 0.00000051
        signs = itertools.product((-1, 1), repeat=len(data))
        extreme = sum(abs(sum(s * v for s, v in zip(pattern, sums))) >= abs(target) - 1e-9
                      for pattern in signs)
        assert abs(float(row["two_sided_sign_p"]) - extreme / 2**len(data)) <= 0.00000051
    for rule in effects:
        positions = [marginal_benchmark(margins[rule, side], score) for side in ("tight", "wide")]
        print(f"{edition}, {rule}: panel- and side-specific independent-pair expectation "
              f"for the score difference {positions[0] - positions[1]:+.4f} bits.")
    return len(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    args = parser.parse_args()
    synthetic()
    print("Planted contrasts reverse on both selections; overlap, geometry and eligibility checks pass.")
    boxes = distance.load_boxes()
    archived = read("line-pairs.csv")
    uncertainty = read("line-width-uncertainty.csv")
    for edition in ivtff.EDITIONS:
        total = verify_edition(edition, ivtff.load(edition, args.inputs), boxes, archived, uncertainty)
        print(f"{edition}: {total} selected pairs, training scores and quire sign probabilities verified.")


if __name__ == "__main__":
    main()
