"""Search for repeated contiguous EVA tokens and compare with within-line shuffles.

Run as a companion to text-analysis/corpus/analyze.py from the supplied directory structure.
    python repeated_passages.py --output results
Use --inputs DIRECTORY for offline use with the two SHA-256-verified source files.
"""
import argparse
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "corpus"))
from analyze import LOCUS, PAGE, SECTIONS, SOURCES, read_source, write_csv

EXAMPLES = {
    ("ol", "shedy", "qokedy", "qokeedy"): "longest confirmed repeat",
    ("daiin", "cthor", "chol"): "shared line opening",
    ("chaiin", "chcthy", "ctho"): "herbal passages in different quires",
    ("chey", "qol", "chedy"): "bath and star-entry paragraphs",
    ("chedy", "qokeey", "qokeey"): "star-entry paragraphs, repeated last token",
    ("aiin", "al", "y"): "paragraph and circular band",
    ("chol", "chol", "chol"): "three copies in succession",
}
BARRIER = "?"


def read_loci(raw, split_doubtful=True):
    loci = {}
    for line in raw.splitlines():
        page = PAGE.match(line)
        if page:
            panel = page[1]
            data = dict(re.findall(r"\$(\w)=(\S)", page[2]))
            number = re.match(r"f(\d+)", panel)
            # The single Rosettes panel crosses f85/f86. Keep the entire foldout
            # together for cross-folio comparisons, including the outer panels.
            folio = int(number[1]) if number else 85
            if folio == 86:
                folio = 85
            continue
        m = LOCUS.match(line)
        if not m or m[3] == "!":
            continue
        assert m[1] == panel
        txt = m[5].replace("<->", ".?.").replace("<~>", ".?.")
        txt = re.sub(r"<[^>]*>", "", txt)
        txt = txt.replace(",", "." if split_doubtful else "")
        words = tuple(w if re.fullmatch("[a-z]+", w) else BARRIER
                      for w in txt.split(".") if w)
        loci[panel+"."+m[2]] = (words, folio, data, m[4])
    return loci


def index_ngrams(loci, n):
    index = defaultdict(list)
    for locus, (words, folio, data, kind) in loci.items():
        for start in range(len(words)-n+1):
            form = words[start:start+n]
            if BARRIER not in form:
                index[form].append((locus, start))
    return {form: positions for form, positions in index.items()
            if len({loci[k][1] for k,i in positions}) >= 2}


def runs_for_null(loci):
    # Positive integer codes speed exact equality comparisons by packing distinct
    # token IDs into disjoint bit fields. Zero is reserved for no token.
    vocabulary = {}
    runs = []
    for words, folio, _, _ in loci.values():
        run = []
        for w in (*words, BARRIER):
            if w == BARRIER:
                if len(run) >= 3:
                    runs.append((folio, run))
                run = []
            else:
                run.append(vocabulary.setdefault(w, len(vocabulary)+1))
    return runs, max(vocabulary.values()).bit_length()


def count_repeated(runs, width, rng=None):
    seen = {3: {}, 4: {}}
    counts = {3: 0, 4: 0}
    mask3 = (1 << (3*width))-1
    mask4 = (1 << (4*width))-1
    for leaf, run in runs:
        if rng and len(run) >= 4:
            middle = run[1:-1]
            rng.shuffle(middle)
            seq = [run[0], *middle, run[-1]]
        else:
            seq = run
        code = 0
        for j, token in enumerate(seq):
            code = ((code << width) | token) & mask4
            if j < 2:
                continue
            key = code & mask3
            for n, group in ((3,key), (4,code)) if j >= 3 else ((3,key),):
                first_leaf = seen[n].get(group)
                if first_leaf is None:
                    seen[n][group] = leaf
                elif first_leaf != leaf and first_leaf != -1:
                    counts[n] += 1
                    seen[n][group] = -1
    return counts


def permutations(loci, edition, repeats, seed, true_indexes):
    runs, width = runs_for_null(loci)
    actual = count_repeated(runs, width)
    assert actual == {n: len(true_indexes[n]) for n in (3,4)}
    results = {3: [], 4: []}
    rng = random.Random(seed)
    for rep in range(repeats):
        for n, count in count_repeated(runs, width, rng).items():
            results[n].append(count)
    rows = []
    for n, values in results.items():
        ordered = sorted(values)
        rows.append({"edition": edition, "tokens_in_sequence": n,
                     "observed_repeated_types": actual[n], "null_repetitions": repeats,
                     "seed": seed, "null_mean": round(statistics.mean(values), 2),
                     "null_2.5pct": ordered[int(0.025*repeats)],
                     "null_97.5pct": ordered[int(0.975*repeats)],
                     "null_min": ordered[0], "null_max": ordered[-1],
                     "permutations_at_or_above_observed": sum(v >= actual[n] for v in values),
                     "one_sided_monte_carlo_p": round(
                         (1+sum(v >= actual[n] for v in values))/(repeats+1),6)})
    return rows


def opening_frames(texts, repetitions, output):
    first, second = texts.values()
    third_by_register = defaultdict(list)
    rows = []
    for k, (words, folio, data, kind) in first.items():
        if not (kind.startswith("P") and k in second and
                second[k][3].startswith("P") and len(words) >= 3):
            continue
        trio = words[:3]
        if trio != second[k][0][:3] or BARRIER in trio:
            continue
        a,b,c = trio
        group = (data["I"], data.get("L",""), data.get("H",""))
        third_by_register[group].append((len(rows),c))
        rows.append((k, folio, a, b, c))

    def groups(current):
        grouped = defaultdict(list)
        for (k, leaf, a, b, _), c in zip(rows,current):
            grouped[a,c].append((k,leaf,b))
        valid = []
        for (a,c), found in grouped.items():
            leaves = {leaf for k,leaf,b in found}
            middle = {b for k,leaf,b in found}
            if len(leaves) >= 3 and len(middle) >= 2:
                valid.append((a,c,len(leaves),len(middle),found))
        return valid

    true_ends = [c for k,leaf,a,b,c in rows]
    actual = sorted(groups(true_ends), key=lambda x:(-x[2],x[0],x[1]))
    actual_count = len(actual)
    actual_max = max((f[2] for f in actual), default=0)
    rng = random.Random(45290)
    tails = []
    for rep in range(repetitions):
        shuffled = list(true_ends)
        for members in third_by_register.values():
            ends = [c for i,c in members]
            rng.shuffle(ends)
            for (i,_), c in zip(members, ends):
                shuffled[i] = c
        simulated = groups(shuffled)
        tails.append((len(simulated), max((x[2] for x in simulated), default=0)))
    output_rows = []
    for a,c,leaves,middles,locations in actual:
        for k,leaf,b in locations:
            output_rows.append({"line_opening_frame":a+" [...] "+c,
                                "distinct_leaf_units":leaves,"distinct_middle_forms":middles,
                                "locus":k,"middle_form":b,"opening_EVA":a+" "+b+" "+c,
                                "illustration_class":SECTIONS[first[k][2]["I"]]})
    write_csv(output/"line-opening-frames.csv",output_rows)
    summary = []
    for i,(observed,metric) in enumerate(((actual_count,"number of qualifying frames"),
                                          (actual_max,"most leaves for any frame"))):
        vals = [v[i] for v in tails]
        summary.append({"statistic":metric,"eligible_agreeing_loci":len(rows),
                        "observed":observed,"null_mean":round(statistics.mean(vals),2),
                        "null_min":min(vals),"null_max":max(vals),"permutations":repetitions,
                        "seed":45290,"at_or_above":sum(v>=observed for v in vals),
                        "one_sided_monte_carlo_p":round(
                            (1+sum(v>=observed for v in vals))/(repetitions+1),6)})
    write_csv(output/"line-opening-null.csv",summary)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path("results"))
    parser.add_argument("--permutations", type=int, default=199)
    opts = parser.parse_args()
    if opts.permutations < 1:
        parser.error("use at least one permutation")
    opts.output.mkdir(parents=True,exist_ok=True)
    editions = list(SOURCES)
    texts = {name:read_loci(read_source(name, opts.inputs)) for name in editions}
    # ZL distinguishes doubtful from definite word spaces. Repeat the example
    # lookup after joining across doubtful spaces, keeping all other rules fixed.
    zname = editions[0]
    joined_loci = read_loci(read_source(zname, opts.inputs), split_doubtful=False)
    joined = {n:index_ngrams(joined_loci,n) for n in (3,4)}
    sensitivity = [{"edition":zname, "length":len(seqs),
                    "doubtful_spaces":"joined", "EVA":" ".join(seqs),
                    "cross_leaf_loci":" | ".join(k for k,i in joined[len(seqs)].get(seqs, []))}
                   for seqs in EXAMPLES]
    write_csv(opts.output/"doubtful-spaces.csv",sensitivity)
    opening_frames(texts, opts.permutations, opts.output)
    indexes = {}
    null = []
    raw_counts = []
    for name, loci in texts.items():
        indices = {}
        n = 2
        while True:
            found = index_ngrams(loci, n)
            indices[n] = found
            raw_counts.append({"edition":name, "tokens_in_sequence":n,
                               "distinct_cross_leaf_repeated_sequences":len(found)})
            if not found:
                break
            n += 1
        indexes[name] = indices
        null += permutations(loci, name, opts.permutations, 408610, indices)
    concordance = []
    excerpts = []
    first, second = editions
    base = texts[first]
    for n in range(3,min(max(indexes[first]),max(indexes[second]))+1):
        shared = indexes[first][n].keys() & indexes[second][n].keys()
        for phrase in sorted(shared):
            # Same phrase in BOTH transcriptions at the SAME pair of loci.
            by_edition = {ed: defaultdict(list) for ed in editions}
            for ed in editions:
                for k,i in indexes[ed][n][phrase]:
                    by_edition[ed][k].append(i)
            matched = set(by_edition[first]) & set(by_edition[second])
            folios = {base[k][1] for k in matched}
            if len(folios) < 2:
                continue
            matches = sorted(matched, key=lambda k:(base[k][1], k.split(".")[0],
                                                      int(k.split(".")[1])))
            quires = {base[k][2]["Q"] for k in matches}
            sheets = {(base[k][2]["Q"], base[k][2]["B"]) for k in matches}
            classes = sorted({SECTIONS[base[k][2]["I"]] for k in matches})
            concordance.append({"length":n,"EVA":" ".join(phrase),
                                "confirmed_loci":len(matches),"distinct_leaf_units":len(folios),
                                "distinct_quires":len(quires),"distinct_bifolia":len(sheets),
                                "illustration_classes":" | ".join(classes),
                                "same_loci_both_editions":" | ".join(matches)})
            if phrase not in EXAMPLES:
                continue
            for k in matches:
                words, folio, data, kind = base[k]
                for ed in editions:
                    tokens = texts[ed][k][0]
                    for i in by_edition[ed][k]:
                        excerpts.append({"example":EXAMPLES[phrase], "EVA":" ".join(phrase),
                                         "locus":k, "locus_type":kind,
                                         "illustration_class":SECTIONS[data["I"]],
                                         "quire":ord(data["Q"])-64,"bifolium":data["B"],
                                         "Davis_hand":data.get("H",""),"Currier":data.get("L",""),
                                         "edition":ed, "left_context":" ".join(tokens[max(0,i-3):i]),
                                         "right_context":" ".join(tokens[i+n:i+n+3]),
                                         "begins_locus":int(i==0),"ends_locus":int(i+n==len(tokens))})
    write_csv(opts.output/"passage-lengths.csv",raw_counts)
    write_csv(opts.output/"agreed-passages.csv",concordance)
    write_csv(opts.output/"paired-excerpts.csv",excerpts)
    write_csv(opts.output/"permutation-comparison.csv",null)


if __name__ == "__main__":
    main()
