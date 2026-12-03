"""Cross-quire caption placement and Q15 layout-matched paragraph transfer."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff  # noqa: E402 (sibling repository reader)

HERE = Path(__file__).resolve().parent
QUIRE = {"O": "Q15", "S": "Q19"}
KINDS = {"Lc", "Lf"}


def write_table(out, name, rows):
    with (out / (name + ".csv")).open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def image_records():
    records = defaultdict(list)
    with (ROOT / "inputs/facsimile/scan-register.csv").open() as source:
        for row in csv.DictReader(source):
            for folio in row["folio_or_panels"].split(" / "):
                if row["yale_image_record"] not in records[folio]:
                    records[folio].append(row["yale_image_record"])
    return {folio: " ".join(images) for folio, images in records.items()}


def labels(pages):
    result = []
    for page in pages:
        for loc in page.loci:
            if loc.kind not in KINDS or loc.hand != "1":
                continue
            clean = len(loc.tokens) == 1 and loc.tokens[0].clean
            result.append(
                dict(
                    panel=page.name,
                    bifolium=page.bifolio,
                    kind=loc.kind,
                    locus=loc.ident,
                    spelling=" ".join(t.text for t in loc.tokens),
                    eligible=bool(clean),
                )
            )
    return result


def dictionary(training):
    by_word = defaultdict(lambda: defaultdict(list))
    for row in training:
        if row["eligible"]:
            by_word[row["spelling"]][row["kind"]].append(row["locus"])
    return by_word


def evidence(word, book):
    classes = book.get(word, {})
    if len(classes) != 1:
        return 0
    return 1 if "Lc" in classes else -1


def exact_group(scores, n_vessel):
    """Count sums for uniformly choosing n_vessel positions from this group."""
    n = Counter(scores)
    dist = Counter()
    for high in range(min(n_vessel, n[1]) + 1):
        for low in range(min(n_vessel - high, n[-1]) + 1):
            zero = n_vessel - high - low
            if zero <= n[0]:
                dist[high - low] += (
                    comb(n[1], high) * comb(n[-1], low) * comb(n[0], zero)
                )
    assert sum(dist.values()) == comb(len(scores), n_vessel)
    return dist


def placement(edition, direction, held, book, train, records):
    panel_kinds = defaultdict(set)
    for row in held:
        if row["eligible"]:
            panel_kinds[row["panel"]].add(row["kind"])
    rows, tested = [], []
    for row in held:
        word = row["spelling"]
        eligible = row["eligible"]
        use = eligible and panel_kinds[row["panel"]] == KINDS
        score = evidence(word, book) if eligible else ""
        prior = book.get(word, {}) if eligible else {}
        rows.append(
            dict(
                edition=edition,
                train_to_test=direction,
                **row,
                in_test=use,
                prediction=score,
                prior_fragment_loci=" ".join(prior.get("Lf", [])),
                prior_container_loci=" ".join(prior.get("Lc", [])),
                yale_images=records.get(row["panel"], ""),
            )
        )
        if use:
            tested.append((row, score))
    results = []
    for control in ("panel", "panel_length_eo"):
        strata = defaultdict(list)
        for row, score in tested:
            word = row["spelling"]
            key = (row["panel"],)
            if control != "panel":
                key += (
                    0 if len(word) <= 4 else 1 if len(word) <= 6 else 2,
                    "eo" in word,
                )
            strata[key].append((score, row["kind"] == "Lc"))
        joint = Counter({0: 1})
        for group in strata.values():
            small = exact_group([s for s, _ in group], sum(c for _, c in group))
            larger = Counter()
            for x, a in joint.items():
                for y, b in small.items():
                    larger[x + y] += a * b
            joint = larger
        n = sum(joint.values())
        mean = Fraction(sum(k * v for k, v in joint.items()), n)
        observed = sum(s for row, s in tested if row["kind"] == "Lc")
        tail = sum(v for k, v in joint.items() if k >= observed)
        results.append(
            dict(
                edition=edition,
                train_to_test=direction,
                control=control,
                training_eligible=sum(r["eligible"] for r in train),
                training_total=len(train),
                training_fragment_only_types=sum(
                    set(v) == {"Lf"} for v in book.values()
                ),
                training_container_only_types=sum(
                    set(v) == {"Lc"} for v in book.values()
                ),
                training_shared_types=sum(len(v) == 2 for v in book.values()),
                tested_panels=len({r["panel"] for r, _ in tested}),
                fragment=sum(r["kind"] == "Lf" for r, _ in tested),
                container=sum(r["kind"] == "Lc" for r, _ in tested),
                learned_type_positions=sum(s != 0 for _, s in tested),
                learned_distinct_types=len({r["spelling"] for r, s in tested if s}),
                predicted_right=sum(
                    (r["kind"] == "Lc") == (s == 1) for r, s in tested if s
                ),
                observed_vessel_score=observed,
                expected_score=float(mean),
                excess=float(observed - mean),
                distinct_null_scores=len(joint),
                null_min=min(joint),
                null_max=max(joint),
                tail_count=tail,
                permutations=n,
                p_exact=float(Fraction(tail, n)),
            )
        )
    return rows, results


def paragraphs(page):
    block = []
    for loc in page.loci:
        keep = loc.kind in {"P0", "P1"} and loc.hand == "1" and bool(loc.tokens)
        if block and (not keep or loc.tokens[0].para_start):
            yield block
            block = []
        if keep:
            block.append(loc)
            if loc.tokens[-1].para_end:
                yield block
                block = []
    if block:
        yield block


def windows(edition, pages, book, records):
    rows = []
    for page in pages:
        for lines in paragraphs(page):
            survivors = [
                (t.text, loc.ident)
                for loc in lines
                for i, t in enumerate(loc.tokens[1:-1], 1)
                if t.clean and t.sep == "." and loc.tokens[i + 1].sep == "."
            ]
            sample = survivors[:8]
            words = [w for w, _ in sample]
            hits = [w for w in words if evidence(w, book) == -1]
            vessel = [w for w in words if evidence(w, book) == 1]
            rows.append(
                dict(
                    edition=edition,
                    leaf=int(page.leaf),
                    panel=page.name,
                    bifolium=page.bifolio,
                    section=page.section,
                    start=lines[0].ident,
                    end=lines[-1].ident,
                    n_lines=len(lines),
                    n_eligible_words=len(survivors),
                    test=len(words) == 8,
                    sample=" ".join(words),
                    sample_lines=" ".join(line for _, line in sample),
                    multi_line=len({line for _, line in sample}) > 1,
                    eo=sum("eo" in w for w in words),
                    fragment_hits=len(hits),
                    fragment_hits_without_eo=sum("eo" not in w for w in hits),
                    container_hits=len(vessel),
                    fragment_forms=" ".join(hits),
                    container_forms=" ".join(vessel),
                    yale_images=records.get(page.name, ""),
                )
            )
    return rows


def compare(edition, rows):
    by_leaf = defaultdict(lambda: defaultdict(list))
    for r in rows:
        if r["test"]:
            by_leaf[r["leaf"]][r["multi_line"], r["eo"]].append(r)
    leaves = sorted({r["leaf"] for r in rows})
    assert leaves == [87, 88, 89, 90]
    pairs, assignments = [], []
    for key in ("fragment_hits", "fragment_hits_without_eo", "container_hits"):
        deltas, weights = {}, {}
        for a, b in combinations(leaves, 2):
            a_cells, b_cells = by_leaf[a], by_leaf[b]
            common = a_cells.keys() & b_cells.keys()
            total, delta = 0, Fraction()
            for cell in common:
                asamp, bsamp = a_cells[cell], b_cells[cell]
                weight = min(len(asamp), len(bsamp))
                da = Fraction(sum(x[key] for x in asamp), 8 * len(asamp))
                db = Fraction(sum(x[key] for x in bsamp), 8 * len(bsamp))
                delta += weight * (db - da)
                total += weight
            d = delta / total if total else None
            deltas[a, b], deltas[b, a] = d, -d if d is not None else None
            weights[a, b] = weights[b, a] = total
            pairs.append(
                dict(
                    edition=edition,
                    outcome=key,
                    leaf_a=a,
                    leaf_b=b,
                    shared_cells=len(common),
                    matched_windows_per_side=total,
                    rate_b_minus_a=float(d) if d is not None else "",
                )
            )
        ranks = []
        for pharma in combinations(leaves, 2):
            contrasts = [
                (a, b)
                for a in leaves
                if a not in pharma
                for b in pharma
                if deltas[a, b] is not None
            ]
            avg = (
                sum((deltas[p] for p in contrasts), Fraction()) / len(contrasts)
                if contrasts
                else None
            )
            ranks.append((pharma, avg, contrasts))
        for pharma, avg, contrasts in ranks:
            valid = [v for _, v, _ in ranks if v is not None]
            coherent = [
                v for pp, v, _ in ranks if pp in [(88, 89), (87, 90)] and v is not None
            ]
            same_sheet = pharma in [(88, 89), (87, 90)]
            assignments.append(
                dict(
                    edition=edition,
                    outcome=key,
                    putative_pharma_leaves=" ".join(map(str, pharma)),
                    observed=pharma == (88, 89),
                    intact_bifolia=same_sheet,
                    supported_cross_pairs=len(contrasts),
                    sum_pair_matched_windows=sum(weights[p] for p in contrasts),
                    pharma_minus_herbal_rate=float(avg) if avg is not None else "",
                    inclusive_leaf_tail=sum(v >= avg for v in valid)
                    if avg is not None
                    else "",
                    leaf_allocations=len(valid),
                    inclusive_bifolium_tail=sum(v >= avg for v in coherent)
                    if same_sheet and avg is not None
                    else "",
                    bifolium_allocations=len(coherent) if same_sheet else "",
                )
            )
    return pairs, assignments


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", "--output", type=Path, default=HERE)
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    records = image_records()
    tables = defaultdict(list)
    for edition in ("ZL", "IT"):
        pages = [
            p
            for p in ivtff.load(edition, args.inputs)
            if p.language == "A"
            and p.variables.get("H") == "1"
            and p.quire in QUIRE
            and p.section in {"pharmaceutical", "herbal"}
        ]
        groups = {q: [p for p in pages if p.quire == q] for q in QUIRE}
        caps = {q: labels(pp) for q, pp in groups.items()}
        for train, test in (("S", "O"), ("O", "S")):
            detail, summary = placement(
                edition,
                QUIRE[train] + "_to_" + QUIRE[test],
                caps[test],
                dictionary(caps[train]),
                caps[train],
                records,
            )
            tables["caption-loci"].extend(detail)
            tables["caption-transfer"].extend(summary)
        detail = windows(edition, groups["O"], dictionary(caps["S"]), records)
        pairs, assignments = compare(edition, detail)
        tables["paragraph-windows"].extend(detail)
        tables["paragraph-pairs"].extend(pairs)
        tables["paragraph-assignments"].extend(assignments)
    for name, values in tables.items():
        write_table(args.out, name, values)


if __name__ == "__main__":
    main()
