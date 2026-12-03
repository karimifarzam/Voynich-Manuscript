"""Compare the pool pairs in Quire 13. Usage: see README.txt."""
import argparse
import csv
import itertools
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

CORPUS = Path(__file__).resolve().parents[2] / "corpus"
sys.path.insert(0, str(CORPUS))
from analyze import PAGE, LOCUS, SOURCES, read_source, write_csv

TARGETS = [("f78v", "f81r"), ("f76v", "f83r")]


def load_pages(raw):
    pages = {}
    for line in raw.splitlines():
        header = PAGE.match(line)
        if header:
            page, metadata = header.groups()
            if "$Q=M " in metadata:
                pages[page] = []
            continue
        locus = LOCUS.match(line)
        if not locus:
            continue
        page, number, locator, kind, contents = locus.groups()
        if page not in pages or locator == "!" or not kind.startswith("P"):
            continue
        contents = contents.replace("<->", ".|.").replace("<~>", ".|.")
        contents = re.sub(r"<[^>]*>", "", contents)
        items = re.split(r"[.,]", contents)
        words = [w if re.fullmatch("[a-z]+", w) else None for w in items if w]
        pages[page].append((f"{page}.{number}", words))
    assert len(pages) == 20 and all(pages.values())
    return pages


def vocabulary(lines):
    return Counter(w for _, words in lines for w in words if w)


def phrases(lines, size):
    locations = defaultdict(list)
    for locus, words in lines:
        for i in range(len(words) - size + 1):
            seq = tuple(words[i:i+size])
            if all(seq):
                locations[seq].append(locus)
    return locations


def cosine(a, b):
    return sum(v*b.get(w, 0) for w,v in a.items()) / math.sqrt(
        sum(v*v for v in a.values()) * sum(v*v for v in b.values()))


def analyze(name, raw):
    pages = load_pages(raw)
    counts = {p:vocabulary(lines) for p,lines in pages.items()}
    quire_totals = sum(counts.values(), Counter())
    top_three = {w for w, _ in quire_totals.most_common(3)}
    reduced = {p:{w:n for w,n in profile.items() if w not in top_three}
               for p,profile in counts.items()}
    df = Counter(w for counts_p in counts.values() for w in counts_p)
    idf = {w:1+math.log(21/(1+num)) for w,num in df.items()}
    weighted = {p:{w:count*idf[w] for w,count in cs.items()} for p,cs in counts.items()}
    ngrams = {n:{p:phrases(lines,n) for p,lines in pages.items()} for n in [2,3]}
    rows = []
    loci = []
    for v, r in itertools.product(range(75,85), repeat=2):
        if v == r:
            continue
        a,b = f"f{v}v", f"f{r}r"
        bigrams = sorted(ngrams[2][a].keys() & ngrams[2][b].keys())
        trigrams = sorted(ngrams[3][a].keys() & ngrams[3][b].keys())
        if (a,b) in TARGETS:
            for n, seqs in [(2,bigrams), (3,trigrams)]:
                for seq in seqs:
                    loci.append(dict(edition=name, verso=a,recto=b,length=n,
                                     sequence=" ".join(seq),
                                     verso_loci=" ".join(ngrams[n][a][seq]),
                                     recto_loci=" ".join(ngrams[n][b][seq]),
                                     quire_pages_using_sequence=sum(seq in profile for profile in ngrams[n].values())))
        end = vocabulary(pages[a][-2:])
        start = vocabulary(pages[b][:2])
        rows.append(dict(edition=name,verso=a,recto=b,earlier_verso=v<r,
                         same_bifolium=v+r==159,current_facing=r==v+1,
                         within_quire_tfidf_cosine=cosine(weighted[a],weighted[b]),
                         raw_cosine=cosine(counts[a],counts[b]),
                         without_top_three_cosine=cosine(reduced[a],reduced[b]),
                         shared_bigram_types=len(bigrams),shared_trigram_types=len(trigrams),
                         end2_start2_cosine=cosine(end,start),
                         end2_start2_shared_types=" ".join(sorted(end.keys()&start.keys()))))
    return rows,loci


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("--output", type=Path, default=Path(__file__).parent)
    args = parser.parse_args()
    rows = []
    loci = []
    summaries = []
    for source in SOURCES:
        scores, seqs = analyze(source,read_source(source,args.inputs))
        rows.extend(scores)
        loci.extend(seqs)
        for (a,b) in TARGETS:
            target = next(s for s in scores if (s["verso"],s["recto"])==(a,b))
            for name,pool in [("all_cross_leaf",scores),
                              ("earlier_verso",[s for s in scores if s["earlier_verso"]]),
                              ("same_bifolium",[s for s in scores if s["same_bifolium"]]),
                              ("same_bifolium_inner",[s for s in scores if s["same_bifolium"] and s["earlier_verso"]]),
                              ("fixed_verso",[s for s in scores if s["verso"]==a])]:
                for metric in ["within_quire_tfidf_cosine","raw_cosine","without_top_three_cosine","shared_bigram_types","shared_trigram_types","end2_start2_cosine"]:
                    val = target[metric]
                    summaries.append(dict(edition=source,verso=a,recto=b,comparison_set=name,metric=metric,
                                          value=round(val,6),rank_best=1+sum(s[metric]>val for s in pool),
                                          tied_including_target=sum(s[metric]==val for s in pool),set_size=len(pool)))
    args.output.mkdir(parents=True,exist_ok=True)
    write_csv(args.output/"pair-scores.csv",rows)
    write_csv(args.output/"target-ranks.csv",summaries)
    write_csv(args.output/"shared-sequences.csv",loci)


if __name__ == "__main__":
    main()
