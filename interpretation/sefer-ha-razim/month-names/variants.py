"""Score the Kaufmann spellings and the two cross-witness endings at fixed f67r2 loci."""

import argparse
import csv
import itertools
from collections import Counter
from pathlib import Path

from check import HERE, circular_run, compatible_subsets, get_labels

# Budapest, Kaufmann 244, Academy transcription, p. 17, the fifth firmament list.
# The question marks surround uncertain letters. Keep their months in the wheel.
KAUFMANN = (
    "שעליאל",
    "רגהיאל",
    "דירואור",
    "תענבון",
    "תרו?ד?",
    "גרמואל",
    "פחדרון",
    "יל?ד?נג",
    "או?ד?נגור",
    "מפניאל",
    "אשבדרום",
    "אכדביאל",
)
FINAL_FORMS = str.maketrans("ךםןףץ", "כמנפצ")
SIGNATURES = {"אל": {1, 2, 6, 10, 12}, "יאל": {1, 2, 10, 12}}


def alignment(positions, offset, step):
    return [
        index for index in range(12) if 1 + (offset + step * index) % 12 in positions
    ]


def name_score(targets, offset, step):
    indices = alignment(
        {i for i, name in enumerate(KAUFMANN, 1) if "?" not in name}, offset, step
    )
    names = [KAUFMANN[(offset + step * i) % 12].translate(FINAL_FORMS) for i in indices]
    subsets = compatible_subsets(names, [targets[i] for i in indices])
    # Map to the original twelve slots for display and run length; a skipped name breaks a run.
    choices = [tuple(indices[i] for i in subset) for subset in subsets]
    best = max(choices, key=len)
    return {
        "test": "nine_complete_names",
        "eligible_sites": len(indices),
        "score": len(best),
        "longest_exact_circular_run": max(
            circular_run(subset, 12) for subset in choices
        ),
        "example_site_loci": loci(best),
        "example_ending_units": "",
        "example_ending_ring_total": "",
    }


def loci(indices):
    return " ".join(f"f67r2.{52 + i}" for i in indices)


def ending_score(targets, offset, step, ending, positions):
    width = len(ending)
    sites = alignment(positions, offset, step)
    tails = [tuple(label[-width:]) for label in targets]
    assert all(len(tail) == width for tail in tails)
    counts = Counter(tails[i] for i in sites)
    example, score = counts.most_common(1)[0]
    return {
        "test": f"shared_{width}_unit_ending",
        "eligible_sites": len(sites),
        "score": score,
        "longest_exact_circular_run": "",
        "example_site_loci": loci(i for i in sites if tails[i] == example),
        "example_ending_units": " ".join(example),
        "example_ending_ring_total": tails.count(example),
    }


def verify():
    with (HERE / "names.csv").open(encoding="utf-8") as stream:
        edited = [row["hebrew"] for row in csv.DictReader(stream)]
    for ending, positions in SIGNATURES.items():
        for names in (KAUFMANN, edited):
            assert {
                i for i, word in enumerate(names, 1) if word.endswith(ending)
            } == positions
    assert {i for i, word in enumerate(KAUFMANN, 1) if "?" in word} == {5, 8, 9}
    # A rotated, reversed, distinctly encoded witness must recover all eligible names and endings.
    words = [word.replace("?", "").translate(FINAL_FORMS) for word in KAUFMANN]
    key = {ch: f"unit{n}" for n, ch in enumerate(sorted(set("".join(words))))}
    offset, step = 4, -1
    sample = [
        [key[ch] for ch in words[(offset + step * i) % 12]][::-1] for i in range(12)
    ]
    recovered = [word[::-1] for word in sample]
    assert name_score(recovered, offset, step)["score"] == 9
    for ending, positions in SIGNATURES.items():
        assert ending_score(recovered, offset, step, ending, positions)["score"] == len(
            positions
        )


def calibrate(labels, ending, positions):
    """Compare the observed sites to every equal-size choice, holding the wheel fixed."""
    width = len(ending)
    patterns = set()
    for step, backwards, offset in itertools.product((1, -1), (False, True), range(12)):
        monthly_sites = {}
        for i, label in enumerate(labels):
            target = label[::-1] if backwards else label
            tail = tuple(target[-width:])
            position = 1 + (offset + step * i) % 12
            monthly_sites.setdefault(tail, set()).add(position)
        patterns.update(frozenset(sites) for sites in monthly_sites.values())
    observed = max(len(positions & sites) for sites in patterns)
    controls = itertools.combinations(range(1, 13), len(positions))
    scores = Counter(
        max(len(set(choice) & sites) for sites in patterns) for choice in controls
    )
    meet = sum(count for score, count in scores.items() if score >= observed)
    return observed, meet, sum(scores.values())


def run(output):
    verify()
    with output.open("w", newline="", encoding="utf-8") as stream:
        writer = None
        for edition, units in itertools.product(
            ("ZL", "IT"), ("grouped", "individual")
        ):
            labels = get_labels(edition, units)
            for ending, positions in SIGNATURES.items():
                best, meet, total = calibrate(labels, ending, positions)
                print(
                    f"{edition} {units} {len(ending)}-unit ending: "
                    f"{best}/{len(positions)} sites; {meet}/{total} equal-size "
                    "site sets score at least as highly."
                )
            for step, backwards, offset in itertools.product(
                (1, -1), (False, True), range(12)
            ):
                targets = [label[::-1] if backwards else label for label in labels]
                checks = [name_score(targets, offset, step)] + [
                    ending_score(targets, offset, step, ending, positions)
                    for ending, positions in SIGNATURES.items()
                ]
                for check in checks:
                    row = {
                        "edition": edition,
                        "EVA_units": units,
                        "first_name_position_in_traversal": offset + 1,
                        "order_step": step,
                        "reverse_caption": int(backwards),
                        **check,
                    }
                    if writer is None:
                        writer = csv.DictWriter(
                            stream, fieldnames=row, lineterminator="\n"
                        )
                        writer.writeheader()
                    writer.writerow(row)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE / "variants.csv")
    run(parser.parse_args().output)
