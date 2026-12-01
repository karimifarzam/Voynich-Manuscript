"""Reproduce the Voynich panel inventory and the text tests. Python 3.10+.

Run: python analyze.py --output results
The default fetch verifies each source against its SHA-256. For offline use supply
--inputs DIRECTORY containing ZL3b-n.txt and IT2a-n.txt. Counts use ZL only;
the other transcription provides a sensitivity check and is never added to ZL.
"""
import argparse
import csv
import hashlib
import itertools
import math
import re
import urllib.request
from collections import Counter, defaultdict
from pathlib import Path

SOURCES = {
    "ZL3b-n.txt": "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc",
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
}
URLS = ["https://www.voynich.nu/data/",
        "https://raw.githubusercontent.com/noah-chelednik/voynich-data/ecd4c8145524d90373535ea3d1617d8190dc8208/data_sources/cache/"]
SECTIONS = {"T": "text only", "H": "herbal", "A": "astronomical", "Z": "zodiac",
            "B": "biological", "C": "cosmological", "P": "pharmaceutical", "S": "stars"}
PAGE = re.compile(r"^<(\w+)>\s+<! (.+)>$")
LOCUS = re.compile(r"^<(\w+)\.(\d+),(.)([A-Z]\w)>\s*(.*)$")


def read_source(name, inputs):
    if inputs:
        raw = (inputs / name).read_bytes()
    else:
        errors = []
        for base in URLS:
            try:
                with urllib.request.urlopen(base + name, timeout=25) as response:
                    raw = response.read()
                if hashlib.sha256(raw).hexdigest() == SOURCES[name]:
                    break
                errors.append("checksum differs at " + base)
            except OSError as exc:
                errors.append(str(exc))
        else:
            raise RuntimeError("; ".join(errors))
    if hashlib.sha256(raw).hexdigest() != SOURCES[name]:
        raise ValueError(f"Checksum differs for {name}")
    return raw.decode("ascii")


def parse(raw, split_commas=True):
    pages = {}
    seen = set()
    for line in raw.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        header = PAGE.match(line)
        if header:
            key, values = header.groups()
            assert key not in pages
            leaf = re.match(r"f(\d+)", key)
            pages[key] = {
                "leaf": leaf[1] if leaf else "85/86 foldout",
                "vars": dict(re.findall(r"\$(\w)=(\S)", values)),
                "loci": Counter(), "retained": Counter(), "forms": Counter(),
                "prose": Counter(), "fragment_labels": [], "zodiac_labels": [],
                "zodiac_loci": 0, "candidates": 0,
            }
            continue
        m = LOCUS.match(line)
        if not m:
            raise ValueError(line)
        key, number, locator, kind, txt = m.groups()
        assert key in pages and (key, number) not in seen
        seen.add((key, number))
        if locator == "!":  # A locus explicitly marked as absent in the manuscript.
            continue
        page = pages[key]
        page["loci"][kind[0]] += 1
        txt = txt.replace("<->", ".").replace("<~>", ".")
        txt = re.sub(r"<[^>]*>", "", txt)
        txt = txt.replace(",", "." if split_commas else "")
        candidates = [w for w in txt.split(".") if w]
        clean = [w for w in candidates if re.fullmatch(r"[a-z]+", w)]
        page["candidates"] += len(candidates)
        page["retained"][kind[0]] += len(clean)
        page["forms"].update(clean)
        if kind.startswith("P"):
            page["prose"].update(clean)
        if kind == "Lz":
            page["zodiac_loci"] += 1
        if len(candidates) == len(clean) == 1:
            if kind == "Lf":
                page["fragment_labels"].append(clean[0])
            elif kind == "Lz":
                page["zodiac_labels"].append(clean[0])
    return pages


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def inventory(pages):
    rows = []
    for ident, p in pages.items():
        v = p["vars"]
        rows.append({"panel": ident, "folio": p["leaf"], "quire_code": v["Q"],
                     "illustration": SECTIONS[v["I"]], "currier": v.get("L", ""),
                     "davis_hand": v.get("H", ""), "loci": p["loci"].total(),
                     **{k + "_loci": p["loci"][k] for k in "PLCR"},
                     **{k + "_tokens": p["retained"][k] for k in "PLCR"},
                     "candidate_tokens": p["candidates"],
                     "retained_tokens": p["forms"].total(),
                     "omitted_tokens": p["candidates"] - p["forms"].total(),
                     "most_frequent_forms": " ".join(f"{w}({n})" for w, n in
                                                      p["forms"].most_common(4))})
    return rows


def normalize(counter):
    length = math.sqrt(sum(n*n for n in counter.values()))
    return Counter({w: n/length for w, n in counter.items()})


def dot(first, second):
    return sum(value * second.get(word, 0) for word, value in first.items())


def predict(test, training, classes):
    # Each training leaf contributes one L2-normalized term-frequency vector.
    # Cosine with the class centroid, equal class priors, alphabetical tie break.
    scores = {}
    for cls in classes:
        center = Counter()
        for (q, leaf, label), profile in training.items():
            if label == cls:
                center.update(profile)
        if not center:
            raise ValueError("Cannot assess held-out unit with an absent training class")
        scores[cls] = dot(test, normalize(center))
    return max(sorted(classes), key=scores.get)


def classify(pages, edition, spacing):
    # Analyse like-with-like. Each of these pairs shares both the letter assigned
    # by Currier and the main scribal hand assigned by Davis in the file.
    tasks = [("A", "1", ("H", "P"), ("folio", "quire")),
             ("B", "2", ("B", "H"), ("folio",))]
    rows = []
    for currier, hand, classes, schemes in tasks:
        profiles = defaultdict(Counter)
        for p in pages.values():
            v = p["vars"]
            if v.get("L") == currier and v.get("H") == hand and v["I"] in classes:
                profiles[v["Q"], p["leaf"], v["I"]].update(p["prose"])
        profiles = {k: normalize(v) for k, v in profiles.items() if v}
        for scheme in schemes:
            for (quire, leaf, cls), test in profiles.items():
                train = {k: profile for k, profile in profiles.items()
                         if (k[1] != leaf if scheme == "folio" else k[0] != quire)}
                predicted = predict(test, train, classes)
                rows.append({"edition": edition, "comma_spacing": spacing,
                             "currier": currier, "davis_hand": hand,
                             "held_out_unit": scheme, "quire_code": quire,
                             "folio": leaf, "illustration": SECTIONS[cls],
                             "prediction": SECTIONS[predicted],
                             "correct": int(predicted == cls)})
    return rows


def label_test(pages, edition, spacing):
    # Can a plant-fragment caption be read as a word repeated in the local prose?
    # Shuffle eligible paragraph vocabulary sets within the same physical leaf.
    by_leaf = defaultdict(list)
    for ident, p in pages.items():
        if p["vars"]["I"] == "P" and p["fragment_labels"] and p["prose"]:
            by_leaf[p["leaf"]].append(ident)
    outcomes = [0]
    details = []
    for leaf, panels in by_leaf.items():
        def hits(source, target):
            return sum(w in pages[target]["prose"] for w in pages[source]["fragment_labels"])
        scores = [sum(hits(source, target) for source, target in zip(panels, permutation))
                  for permutation in itertools.permutations(panels)]
        outcomes = [x+y for x in outcomes for y in scores]
        for panel in panels:
            labels = pages[panel]["fragment_labels"]
            details.append({"edition": edition, "comma_spacing": spacing, "folio": leaf,
                            "panel": panel, "eligible_fragment_labels": len(labels),
                            "match_count": hits(panel, panel),
                            "matching_forms": " ".join(w for w in labels if
                                                      w in pages[panel]["prose"])})
    observed = sum(row["match_count"] for row in details)
    summary = {"edition": edition, "comma_spacing": spacing, "panels": len(details),
               "folios": len(by_leaf), "labels": sum(row["eligible_fragment_labels"]
                                                     for row in details),
               "hits": observed, "permutations": len(outcomes),
               "null_mean_hits": round(sum(outcomes) / len(outcomes), 4),
               "one_sided_exact_p": round(sum(x >= observed for x in outcomes)
                                          / len(outcomes), 6)}
    return details, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    predictions, label_details, label_summaries, zodiac = [], [], [], []
    for edition in SOURCES:
        source = read_source(edition, args.inputs)
        for spacing in (["split", "join"] if edition.startswith("ZL") else ["as transcribed"]):
            pages = parse(source, split_commas=spacing != "join")
            if edition.startswith("ZL") and spacing == "split":
                write_csv(args.output / "panel-inventory.csv", inventory(pages))
            zodiac_pages = [p for p in pages.values() if p["vars"]["I"] == "Z"]
            labels = Counter(w for p in zodiac_pages for w in p["zodiac_labels"])
            zodiac.append({"edition": edition, "comma_spacing": spacing,
                           "panels": len(zodiac_pages),
                           "zodiac_loci": sum(p["zodiac_loci"] for p in zodiac_pages),
                           "one_token_labels": labels.total(), "distinct_forms": len(labels),
                           "singletons": sum(n == 1 for n in labels.values())})
            predictions += classify(pages, edition, spacing)
            details, summary = label_test(pages, edition, spacing)
            label_details += details
            label_summaries.append(summary)
    write_csv(args.output / "zodiac-labels.csv", zodiac)
    write_csv(args.output / "held-out-predictions.csv", predictions)
    write_csv(args.output / "fragment-label-matches.csv", label_details)
    write_csv(args.output / "fragment-label-test.csv", label_summaries)
    grouped = defaultdict(lambda: defaultdict(list))
    for row in predictions:
        key = tuple(row[k] for k in ["edition", "comma_spacing", "currier",
                                     "davis_hand", "held_out_unit"])
        grouped[key][row["illustration"]].append(row["correct"])
    for group, classes in grouped.items():
        hits = [(sum(xs), len(xs)) for xs in classes.values()]
        balanced = sum(a/b for a,b in hits)/len(hits)
        print(*group, dict(zip(classes, hits)), f"balanced accuracy {balanced:.3f}")
    for row in label_summaries:
        print(row)


if __name__ == "__main__":
    main()
