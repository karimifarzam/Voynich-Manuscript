"""Compare complete Hebrew lists with f68r2's 24 star captions, in any order."""

import argparse
import csv
import re
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CAPTION = re.compile(r"^<f68r2\.(\d+),@Ls>\s+(\S+)\s*$")
BENCH = r"c[kptf]h|ch|sh"
POLICIES = {
    "EVA": re.compile(r"[a-z]"),
    "benches": re.compile(BENCH + r"|[a-z]"),
    "benches+runs": re.compile(BENCH + r"|e+|i+|[a-z]"),
}
FINALS = str.maketrans("ךםןףץ", "כמנפצ")
OTHERS = "_"  # A possible value for o that occurs in none of the supplied names.


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as infile:
        return list(csv.DictReader(infile))


def write_rows(path, rows):
    with path.open("w", encoding="utf-8", newline="") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_captions(filename):
    records = []
    for line in (ROOT / "inputs/transcriptions" / filename).read_text().splitlines():
        if match := CAPTION.fullmatch(line):
            records.append((int(match[1]), match[2]))
    assert [n for n, _ in records] == list(range(7, 31))
    return records


def readings(number, raw, policy, extra_wild):
    if "@" in raw or (extra_wild and number in (7, 30)):
        return None
    expanded = [raw]
    if "[" in raw:
        left, choices, right = re.fullmatch(r"([^\[]*)\[([a-z:]+)\]([a-z]*)", raw).groups()
        expanded = [left + c + right for c in choices.split(":")]
    result = []
    for item in expanded:
        signs = []
        for word in item.split("."):
            tokens = POLICIES[policy].findall(word)
            assert "".join(tokens) == word
            signs.extend(t[0] if policy == "benches+runs" and t[0] in "ei" else t for t in tokens)
        result.append(tuple(signs))
    return result


def vocabularies(filename, label):
    rows = read_rows(HERE / filename)
    assert len(rows) == len({row["id"] for row in rows}) == 24
    fields = [key for key in rows[0] if key != "id"]
    for field in fields:
        yield f"{label}.{field}", {r["id"]: [r[field]] for r in rows}
    yield f"{label}.union", {r["id"]: sorted({r[field] for field in fields}) for r in rows}


def normalize(word, final_forms, reverse):
    # niqqud, spaces, cantillation, and other separators carry no letters here.
    letters = "".join(re.findall(r"[א-ת]", word))
    if final_forms == "fold":
        letters = letters.translate(FINALS)
    return letters[::-1] if reverse else letters


def local_keys(signs, letters, alphabet, bijective):
    """All allowed values of o from one pair; other signs are local to this pair."""
    mapping = dict(zip(signs, letters))
    if any(mapping[sign] != letter for sign, letter in zip(signs, letters)):
        return set()
    if bijective and len(set(mapping.values())) != len(mapping):
        return set()
    if "o" in mapping:
        return {mapping["o"]}
    return alphabet.difference(letters) if bijective else alphabet


def maximum(graph):
    """Maximum-cardinality bipartite matching by augmenting paths."""
    owner = {}

    def place(left, seen):
        for right in graph[left]:
            if right in seen:
                continue
            seen.add(right)
            if right not in owner or place(owner[right], seen):
                owner[right] = left
                return True
        return False

    for left in range(len(graph)):
        place(left, set())
    return len(owner)


def compare(captions, names):
    alphabet = {letter for variants in names.values() for word in variants for letter in word}
    alphabet.add(OTHERS)
    graphs = {key: [] for key in ("length", "pattern")}
    fixed_graphs = {k: {letter: [] for letter in alphabet} for k in ("bijective", "homophonic")}
    known_partners = set()
    for variants in captions:
        length, pattern = [], []
        fixed = {k: {letter: [] for letter in alphabet} for k in fixed_graphs}
        for name, spellings in names.items():
            keys = {"bijective": set(), "homophonic": set()}
            if variants is None:
                length.append(name)
                keys = dict.fromkeys(keys, alphabet)
            else:
                pairs = [(s, w) for s in variants for w in spellings if len(s) == len(w)]
                if pairs:
                    length.append(name)
                for signs, letters in pairs:
                    keys["bijective"].update(local_keys(signs, letters, alphabet, True))
                    keys["homophonic"].update(local_keys(signs, letters, alphabet, False))
                if keys["bijective"]:
                    known_partners.add(name)
            if keys["bijective"]:
                pattern.append(name)
            for kind in keys:
                for letter in keys[kind]:
                    fixed[kind][letter].append(name)
        graphs["length"].append(length)
        graphs["pattern"].append(pattern)
        for kind in fixed:
            for letter in alphabet:
                fixed_graphs[kind][letter].append(fixed[kind][letter])

    # A count proof using only the first caption sign, independent of internal spelling.
    forced_o = sum(v is not None and all(s[0] == "o" for s in v) for v in captions)
    initials = Counter(letter for variants in names.values() for letter in {v[0] for v in variants})
    most_initial = max(initials.values())
    best = {k: max(maximum(graph) for graph in by_letter.values()) for k, by_letter in fixed_graphs.items()}
    return dict(
        length_max=maximum(graphs["length"]),
        local_pattern_max=maximum(graphs["pattern"]),
        fixed_o_pattern_upper=best["bijective"],
        fixed_o_homophonic_upper=best["homophonic"],
        forced_initial_o=forced_o,
        most_any_hebrew_initial=most_initial,
        initial_o_upper=min(len(names), len(captions) - forced_o + most_initial),
        no_known_pattern_partner="|".join(name for name in names if name not in known_partners),
    )


def calibrate():
    # Unordered, bijectively relabelled positive case with a repeated sign and shared o.
    captions = [[tuple(w)] for w in ("oko", "om", "kn", "nmk")]
    names = {"3": ["גב"], "1": ["אגא"], "4": ["בדג"], "2": ["אד"]}
    positive = compare(captions, names)
    assert positive["fixed_o_pattern_upper"] == 4
    names["2"] = ["בב"]
    assert compare(captions, names)["fixed_o_pattern_upper"] < 4
    # Two locally perfect bijections can still require different letters for o.
    crossed = compare([[("o", "p")], [("o", "p", "p")]], {"1": ["אב"], "2": ["גדד"]})
    assert crossed["local_pattern_max"] == 2 and crossed["fixed_o_pattern_upper"] == 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE, help="directory for both generated tables")
    output = parser.parse_args().output
    calibrate()
    vocabs = dict(vocabularies("titles.csv", "books"))
    vocabs.update(vocabularies("ornaments.csv", "ornaments"))
    bounds, captions_out = [], []
    for ed, filename in [("ZL", "ZL3b-n.txt"), ("IT", "IT2a-n.txt")]:
        records = read_captions(filename)
        for number, raw in records:
            options = readings(number, raw, "benches", False)
            shown = "*" if options is None else " / ".join(" ".join(x) for x in options)
            captions_out.append(dict(edition=ed, locus=f"f68r2.{number}", raw=raw, bench_signs=shown))
        for policy in POLICIES:
            for extra_wild in [False, True]:
                captions = [readings(n, raw, policy, extra_wild) for n, raw in records]
                for vocab, words in vocabs.items():
                    for final_forms in ["fold", "distinct"]:
                        for reverse in [False, True]:
                            names = {k: [normalize(x, final_forms, reverse) for x in v] for k, v in words.items()}
                            bounds.append(dict(
                                edition=ed, signs=policy, wildcard_7_and_30=extra_wild,
                                vocabulary=vocab, final_forms=final_forms,
                                hebrew_order="reversed" if reverse else "as_spelled",
                                **compare(captions, names),
                            ))
    output.mkdir(parents=True, exist_ok=True)
    write_rows(output / "captions.csv", captions_out)
    write_rows(output / "bounds.csv", bounds)


if __name__ == "__main__":
    main()
