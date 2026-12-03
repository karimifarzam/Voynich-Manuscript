"""Rerun the word-pattern language ranking of Hauer and Kondrak (2016) on more of the manuscript.

Their method 2 describes every word by its pattern of repeated letters: "seems"
has two letters twice and one once, so its pattern is (2, 2, 1). The pattern
survives any letter substitution and any reordering of letters inside the word.
A text becomes a distribution over patterns, and two texts are compared by the
Bhattacharyya distance between their distributions. Method 1 compares the
sorted relative frequencies of the symbols in the same way.

This is a reimplementation from the published description, not the authors'
code, and the language samples are the 388 Universal Declaration texts
distributed with NLTK (udhr2), not the authors' own set of 380.

    python interpretation/hebrew-ranking/rank.py --output /tmp/hebrew-ranking
"""
import argparse
import csv
import math
import random
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff  # noqa: E402

SEED = 20261201
MIN_WORDS = 600
LANGUAGES = ROOT / "inputs" / "languages"
POINTING = re.compile("[֑-ׇً-ْٰـ]")
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
ALPHABETS = {
    "EVA characters": re.compile(r"[a-z]"),
    "benched groups joined": re.compile(r"c[tkpf]h|ch|sh|[a-z]"),
    "benches and i-strokes joined": re.compile(r"c[tkpf]h|ch|sh|i+[nrlm]?|[a-z]"),
}
SUBSETS = {
    "whole text": lambda p: True,
    "Currier A": lambda p: p.language == "A",
    "Currier B": lambda p: p.language == "B",
    "herbal": lambda p: p.section == "herbal",
    "bathing": lambda p: p.section == "biological",
    "starred paragraphs": lambda p: p.section == "stars",
}
NAMES = {"heb": "Hebrew", "ydd": "Yiddish", "lad": "Ladino", "arb": "Arabic", "lat": "Latin",
         "lat_1": "Latin (second text)", "ita": "Italian", "spa": "Spanish", "cat": "Catalan",
         "fra": "French", "deu_1996": "German", "eng": "English", "mly_latn": "Malay", "maz": "Mazatec",
         "epo": "Esperanto", "pes_1": "Persian", "tur": "Turkish", "ell_monotonic": "Greek",
         "prv": "Occitan (Provencal)", "auv": "Occitan (Auvergnat)", "lnc": "Occitan (Languedocien)",
         "por_PT": "Portuguese", "ces": "Czech", "hun": "Hungarian", "pol": "Polish",
         "urd": "Urdu", "mlt": "Maltese", "amh": "Amharic", "tir": "Tigrinya", "uig_arab": "Uyghur"}


def words_of(text, merge_finals=False):
    text = POINTING.sub("", unicodedata.normalize("NFC", text)).lower()
    if merge_finals:
        text = text.translate(FINALS)
    out = []
    for raw in text.split():
        word = [c for c in raw if unicodedata.category(c)[0] in "LM"]
        if word:
            out.append(tuple(word))
    return out


def pattern(word):
    return tuple(sorted(Counter(word).values(), reverse=True))


def pattern_distribution(words):
    counts = Counter(pattern(w) for w in words)
    total = sum(counts.values())
    return {k: v / total for k, v in counts.items()}


def symbol_distribution(words):
    counts = Counter(c for w in words for c in w)
    total = sum(counts.values())
    return dict(enumerate(sorted((v / total for v in counts.values()), reverse=True)))


def distance(p, q):
    overlap = sum(math.sqrt(v * q[k]) for k, v in p.items() if k in q)
    return -math.log(overlap) if overlap > 0 else float("inf")


METHODS = {"word patterns": pattern_distribution, "symbol frequencies": symbol_distribution}


def languages():
    out = {}
    with zipfile.ZipFile(LANGUAGES / "udhr2.zip") as archive:
        for name in sorted(archive.namelist()):
            if name.endswith(".txt"):
                words = words_of(archive.read(name).decode("utf-8"))
                if len(words) >= MIN_WORDS:
                    out[Path(name).stem] = words
    return out


def voynich(edition, alphabet, subset, join_doubtful=False):
    pick, units = SUBSETS[subset], ALPHABETS[alphabet]
    out = []
    for page in ivtff.load(edition):
        if not pick(page):
            continue
        for locus in page.loci:
            if not locus.kind.startswith("P"):
                continue
            run = []
            for token in locus.tokens:
                if join_doubtful and token.sep == "," and run and run[-1] is not None and token.clean:
                    run[-1] = run[-1] + token.text
                else:
                    run.append(token.text if token.clean else None)
            out.extend(tuple(units.findall(text)) for text in run if text)
    return out


def ranked(sample, table):
    return sorted((distance(sample, dist), code) for code, dist in table.items())


def label(code):
    return NAMES.get(code, code)


def write(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def devowel(words):
    out = []
    for word in words:
        kept = tuple(c for c in word if unicodedata.normalize("NFD", c)[0] not in "aeiou")
        if kept:
            out.append(kept)
    return out


def is_latin(words):
    letters = [c for w in words[:300] for c in w]
    return sum("LATIN" in unicodedata.name(c, "") for c in letters) > 0.9 * len(letters)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    parser.add_argument("--draws", type=int, default=200)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    corpus = languages()
    extras = {
        "Genesis, consonants only": words_of((LANGUAGES / "genesis-consonants.txt").read_text(encoding="utf-8")),
        "Kuzari part 3, Ibn Tibbon's Hebrew (1167)": words_of((LANGUAGES / "kuzari-part-3.txt").read_text(encoding="utf-8")),
    }
    tables = {m: {code: build(words) for code, words in corpus.items()} for m, build in METHODS.items()}
    extra_tables = {m: {name: build(words) for name, words in extras.items()} for m, build in METHODS.items()}

    variants = [(e, a, s, j) for e in ("ZL", "IT") for a in ALPHABETS for s in SUBSETS for j in (False,)]
    variants += [(e, a, "whole text", True) for e in ("ZL",) for a in ALPHABETS]
    ranking, nearest, resample = [], [], []
    rng = random.Random(SEED)
    for edition, alphabet, subset, joined in variants:
        words = voynich(edition, alphabet, subset, joined)
        for method, build in METHODS.items():
            order = ranked(build(words), tables[method])
            codes = [c for _, c in order]
            row = {"edition": edition, "glyph_units": alphabet, "text": subset,
                   "doubtful_spaces": "joined" if joined else "split", "method": method,
                   "words": len(words), "languages": len(order),
                   "hebrew_rank": codes.index("heb") + 1,
                   "hebrew_distance": f"{order[codes.index('heb')][0]:.4f}",
                   "nearest": label(order[0][1]), "nearest_distance": f"{order[0][0]:.4f}",
                   "second": label(order[1][1]), "third": label(order[2][1])}
            for name, dist in extra_tables[method].items():
                d = distance(build(words), dist)
                key = "genesis" if name.startswith("Genesis") else "kuzari"
                row[f"{key}_distance"] = f"{d:.4f}"
                row[f"{key}_rank_if_added"] = 1 + sum(x < d for x, _ in order)
            ranking.append(row)
            for place, (d, code) in enumerate(order[:10], 1):
                nearest.append({"edition": edition, "glyph_units": alphabet, "text": subset,
                                "doubtful_spaces": row["doubtful_spaces"], "method": method,
                                "place": place, "language": label(code), "code": code, "distance": f"{d:.4f}"})
            if method == "word patterns" and not joined and subset in ("whole text", "Currier A", "Currier B", "bathing"):
                ranks = []
                for _ in range(args.draws):
                    part = rng.sample(words, min(1500, len(words)))
                    part_codes = [c for _, c in ranked(build(part), tables[method])]
                    ranks.append(part_codes.index("heb") + 1)
                ranks.sort()
                resample.append({"edition": edition, "glyph_units": alphabet, "text": subset, "sample_words": 1500,
                                 "draws": args.draws, "hebrew_first": sum(r == 1 for r in ranks),
                                 "hebrew_in_top_five": sum(r <= 5 for r in ranks),
                                 "median_hebrew_rank": ranks[len(ranks) // 2], "worst_hebrew_rank": ranks[-1]})
    write(args.output / "ranking.csv", ranking)
    write(args.output / "nearest.csv", nearest)
    write(args.output / "resample.csv", resample)

    # Texts known not to be Hebrew: a cipher of Latin and a generator with no message.
    known = {"Naibbe cipher of Pliny's Latin (Greshko 2025)": "naibbe-pliny.txt",
             "self-citation generator, run 1 (Timm and Schinner's method)": "self-citation-1.txt",
             "self-citation generator, run 2": "self-citation-2.txt",
             "self-citation generator, run 3": "self-citation-3.txt"}
    controls = []
    for name, filename in known.items():
        raw = (LANGUAGES / "controls" / filename).read_text(encoding="utf-8").split()
        plain = [w for w in raw if re.fullmatch("[a-z]+", w)]
        for alphabet, units in ALPHABETS.items():
            order = ranked(pattern_distribution([tuple(units.findall(w)) for w in plain]), tables["word patterns"])
            codes = [c for _, c in order]
            controls.append({"text": name, "glyph_units": alphabet, "words": len(plain),
                             "hebrew_rank": codes.index("heb") + 1,
                             "hebrew_distance": f"{order[codes.index('heb')][0]:.4f}",
                             "latin_rank": codes.index("lat") + 1, "italian_rank": codes.index("ita") + 1,
                             "nearest": label(order[0][1]), "second": label(order[1][1]), "third": label(order[2][1])})
    write(args.output / "controls.csv", controls)

    # Can the method name a language from half of its own short sample, and Hebrew from another Hebrew text?
    check = []
    for method, build in METHODS.items():
        first = {c: build(w[: len(w) // 2]) for c, w in corpus.items()}
        second = {c: build(w[len(w) // 2:]) for c, w in corpus.items()}
        places = []
        for code, dist in first.items():
            places.append([c for _, c in ranked(dist, second)].index(code) + 1)
        check.append({"method": method, "test": "first half of each sample against all second halves",
                      "cases": len(places), "named_first": sum(p == 1 for p in places),
                      "in_top_five": sum(p <= 5 for p in places), "hebrew_place": places[list(first).index("heb")]})
        for name, words in extras.items():
            order = [c for _, c in ranked(build(words), tables[method])]
            check.append({"method": method, "test": f"{name} against the 20th-century samples",
                          "cases": 1, "named_first": int(order[0] == "heb"), "in_top_five": int("heb" in order[:5]),
                          "hebrew_place": order.index("heb") + 1})
            merged = words_of(" ".join("".join(w) for w in words), merge_finals=True)
            order = [c for _, c in ranked(build(merged), tables[method])]
            check.append({"method": method, "test": f"{name}, final letter forms merged",
                          "cases": 1, "named_first": int(order[0] == "heb"), "in_top_five": int("heb" in order[:5]),
                          "hebrew_place": order.index("heb") + 1})
    write(args.output / "identification-check.csv", check)

    # Is the match specific to Hebrew, or to any writing without vowels?
    stripped = {f"{code} without vowels": devowel(words) for code, words in corpus.items() if is_latin(words)}
    stripped = {k: v for k, v in stripped.items() if len(v) >= MIN_WORDS}
    build = pattern_distribution
    pool = dict(tables["word patterns"])
    pool.update({code: build(words) for code, words in stripped.items()})
    abjad = []
    for edition in ("ZL", "IT"):
        for alphabet in ALPHABETS:
            for subset in ("whole text", "Currier B", "bathing"):
                order = ranked(build(voynich(edition, alphabet, subset)), pool)
                codes = [c for _, c in order]
                without = [c for c in codes if c.endswith("without vowels")]
                def show(code):
                    base = code.replace(" without vowels", "")
                    return label(base) + (" without vowels" if code != base else "")
                abjad.append({"edition": edition, "glyph_units": alphabet, "text": subset,
                              "candidates": len(order), "vowelless_candidates": len(stripped),
                              "hebrew_rank": codes.index("heb") + 1,
                              "vowelless_ahead_of_hebrew": sum(c.endswith("without vowels") for c in codes[:codes.index("heb")]),
                              "nearest": show(order[0][1]), "nearest_distance": f"{order[0][0]:.4f}",
                              "hebrew_distance": f"{order[codes.index('heb')][0]:.4f}",
                              "latin_without_vowels_rank": codes.index("lat without vowels") + 1,
                              "italian_without_vowels_rank": codes.index("ita without vowels") + 1,
                              "top_five": "; ".join(show(c) for c in codes[:5])})
    write(args.output / "vowelless-control.csv", abjad)
    print(f"{len(corpus)} language samples; {len(ranking)} rankings written to {args.output}")


if __name__ == "__main__":
    main()
