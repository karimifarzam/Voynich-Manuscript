"""Test the proposed Taura/doaro alignment on the independently identified zodiac wheels."""
import argparse
import csv
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
sys.path.insert(0, str(ROOT / "text-analysis/patterns" / "zodiac"))
from boundaries import ivtff
from compare_wheels import SIGNS, extract

earlier = ROOT / "interpretation/jewish-mysticism/zodiac/check.py"
spec = importlib.util.spec_from_file_location("shared_substitution", earlier)
subst = importlib.util.module_from_spec(spec)
spec.loader.exec_module(subst)

# Drower (1949), printed p. 69, preserving distinctions in the source romanization.
NAMES = dict(zip(
    "Pisces Aries Taurus Gemini Cancer Leo Virgo Libra Scorpio Sagittarius".split(),
    "nuna ’mbra taura silmia sarṭana aria šumbulta qaina arqba hiṭia".split(),
))
# Post-design sensitivity set from the CAL text of Right Ginza 122:16–123:05.
# Remove each dative l- to recover the name, preserving the edition's graphemes.
GINZA_NAMES = NAMES | {"Aries": "ˁmbra", "Gemini": "ṣilmia", "Virgo": "šumbilta"}
OTHERS = [s for s in NAMES if s != "Taurus"]


def report(path, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def inventory(edition):
    raw = ivtff.read_bytes(ivtff.EDITIONS[edition])
    figures, _, _ = extract(raw, edition)
    pools = {"figure": defaultdict(list), "word": defaultdict(list)}
    for r in figures:
        if r["joined_label"] and not (r["panel"] == "f70v2" and r["group"] == 3):
            pools["figure"][r["panel"]].append((f"{r['panel']}.{r['locus']}", r["joined_label"]))
    for page in ivtff.parse(raw):
        if page.name in SIGNS:
            for locus in page.loci:
                for token in locus.tokens:
                    if token.clean:
                        pools["word"][page.name].append((f"{locus.ident}#{token.index + 1}", token.text))
    return pools


def candidates(names, labels, seed):
    """Deduplicate identical keys per sign and panel sign, retaining the first address."""
    pairs = {}
    for sign, plaintext in names.items():
        for panel_sign, items in labels.items():
            unique = {}
            for address, eva, parsed in items:
                key = subst.key_for(plaintext, parsed)
                if key is not None and subst.merge(seed, key) is not None:
                    canonical = tuple(sorted(key.items()))
                    unique.setdefault(canonical, (address, eva, key))
            pairs[sign, panel_sign] = list(unique.values())
    return pairs


def best_score(pools, seed):
    choices = sorted(pools.items(), key=lambda pair: len(pair[1]))
    best = []

    def visit(i, key, sites):
        nonlocal best
        if len(sites) > len(best):
            best = sites
        if len(sites) + len(choices) - i <= len(best) or i == len(choices):
            return
        sign, options = choices[i]
        for loc, eva, new in options:
            merged = subst.merge(key, new)
            if merged is not None:
                visit(i + 1, merged, sites + [(sign, loc, eva)])
        visit(i + 1, key, sites)

    visit(0, seed, [])
    return best


def controls():
    seed = subst.key_for("taura", "doaro")
    assert seed == dict(t="d", a="o", u="a", r="r")
    assert subst.key_for("aruat", "doaro") is None
    assert subst.merge(seed, {"s": "o"}) is None and subst.merge(seed, {"a": "y"}) is None
    planted = dict(seed)
    for char in sorted(set("".join(NAMES.values())) - set(seed)):
        planted[char] = "x" + str(len(planted))
    labels = {s: [(s, "", [planted[c] for c in spelling])] for s, spelling in NAMES.items()}
    pairs = candidates(NAMES, labels, seed)
    assert len(best_score({s: pairs[s,s] for s in OTHERS}, seed)) == len(OTHERS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    output = parser.parse_args().output
    output.mkdir(exist_ok=True, parents=True)
    controls()
    coverage, scores, proper = [], [], []
    for edition in ivtff.EDITIONS:
        for cohort, panels in inventory(edition).items():
            for panel, items in panels.items():
                coverage.append(dict(edition=edition, pool=cohort, panel=panel, sign=SIGNS[panel],
                                     positions=len(items), exact_doaro=sum(eva == "doaro" for _, eva in items)))
            for parsing in ("grouped", "constituent"):
                labels = defaultdict(list)
                for panel, items in panels.items():
                    for loc, eva in items:
                        parsed = ivtff.UNIT.findall(eva) if parsing == "grouped" else list(eva)
                        labels[SIGNS[panel]].append((loc, eva, parsed))
                for source, source_names in (("Drower_1949", NAMES), ("Right_Ginza", GINZA_NAMES)):
                    for direction in ("forward", "reverse"):
                        names = {s: (n if direction == "forward" else n[::-1]) for s, n in source_names.items()}
                        for mode in ("anchored", "unanchored"):
                            base = dict(source=source, edition=edition, pool=cohort, parsing=parsing,
                                        direction=direction, mode=mode)
                            seed = subst.key_for(names["Taurus"], "doaro") if mode == "anchored" else {}
                            if seed is None:
                                scores.append(dict(**base, rotation="", maximum_other_signs="",
                                                   witnesses="anchor has incompatible repeated positions"))
                                continue
                            pairs = candidates(names, labels, seed)
                            for s in OTHERS:
                                for loc, eva, _ in pairs[s,s]:
                                    proper.append(dict(**base, sign=s, name=source_names[s], first_address=loc,
                                                       eva=eva))
                            for shift in range(len(OTHERS)):
                                pools = {s: pairs[s, OTHERS[(i + shift) % len(OTHERS)]]
                                         for i,s in enumerate(OTHERS)}
                                sites = best_score(pools, seed)
                                scores.append(dict(**base, rotation=shift, maximum_other_signs=len(sites),
                                                   witnesses=" | ".join(" ".join(row) for row in sites)))
    report(output / "coverage.csv", coverage)
    report(output / "results.csv", scores)
    report(output / "proper-panel-candidates.csv", proper)


if __name__ == "__main__":
    main()
