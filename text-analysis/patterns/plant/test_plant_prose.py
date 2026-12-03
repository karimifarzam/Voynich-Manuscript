"""Test prose around nine cross-section drawings. Python 3.10+, standard library.
Usage: python test_plant_prose.py INPUT_DIRECTORY OUTPUT_DIRECTORY
Inputs are the pinned Zandbergen–Landini and Takahashi files in the README.
"""
import argparse
import csv
import hashlib
import itertools
import math
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

SOURCES = {
    'ZL3b-n.txt': 'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
    'IT2a-n.txt': '7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
}
# Nine strong pairs selected from Stolfi's images before examining text.
PAIRS = [
    (54, 'f48v', 'f89v2'), (61, 'f48r', 'f89v2'),
    (203, 'f37v', 'f102r1'), (204, 'f1v', 'f102r1'),
    (205, 'f47v', 'f102r2'), (206, 'f32v', 'f102r2'),
    (212, 'f18v', 'f102r2'), (213, 'f23r', 'f102r2'),
    (240, 'f19r', 'f102v1'),
]
SEED = 17321
REPLICATES = 20000


def read_pages(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCES[path.name]:
        raise ValueError(f'Unexpected input version: {path.name}')
    meta, words, bigrams = {}, defaultdict(Counter), defaultdict(set)
    for line in raw.decode('ascii').splitlines():
        header = re.match(r'^<(\w+)>\s+<! (.+)>$', line)
        if header:
            meta[header[1]] = dict(re.findall(r'\$(\w)=(\S)', header[2]))
            continue
        loc = re.match(r'^<(\w+)\.\d+,([^!])P\w>\s*(.*)$', line)
        if not loc:
            continue
        page, _, payload = loc.groups()
        # Exclude ambiguous forms; never bridge a gap, insertion or an unknown token
        # for adjacent-word matches. Commas are treated as spaces for both tests.
        chunks = re.split(r'<->|<~>', payload)
        for chunk in chunks:
            clean = re.sub(r'<[^>]*>', '', chunk)
            sequence = [w for w in re.split(r'[.,]', clean) if w]
            valid = [bool(re.fullmatch('[a-z]+', w)) for w in sequence]
            words[page].update(w for w, ok in zip(sequence, valid) if ok)
            for i in range(len(sequence)-1):
                if valid[i] and valid[i+1]:
                    bigrams[page].add(tuple(sequence[i:i+2]))
    return meta, words, bigrams


def scores(meta, words):
    # Compute IDF once without pair labels, from all illustrated plant and
    # pharmaceutical prose panels. Sublinear TF and length normalization curb
    # dominance by page size and repeated function-like tokens.
    pages = [p for p in words if meta[p].get('I') in ('H', 'P') and words[p]]
    df = Counter(w for p in pages for w in words[p])
    vectors = {}
    for page in pages:
        vector = {w:(1+math.log(c))*(1+math.log((1+len(pages))/(1+df[w])))
                  for w,c in words[page].items()}
        norm = math.sqrt(sum(x*x for x in vector.values()))
        vectors[page] = {w:x/norm for w,x in vector.items()}
    herbs = [p for p in pages if meta[p]['I']=='H']
    pharma = [p for p in pages if meta[p]['I']=='P']
    sim = {(h,p):sum(x*vectors[p].get(w,0) for w,x in vectors[h].items())
           for h in herbs for p in pharma}
    return sim, df, herbs, pharma, vectors


def test_row(edition, name, n, observed, null, exact):
    count = sum(x >= observed-1e-12 for x in null)
    p = count/len(null) if exact else (1+count)/(1+len(null))
    return {'edition':edition, 'test':name, 'pairs':n,
            'observed_mean_cosine':round(observed,6),
            'null_mean_cosine':round(mean(null),6), 'assignments':len(null),
            'upper_tail_count':count, 'one_sided_p':round(p,6)}


def within_f102(sim, edition):
    pairs = [(h,p) for _,h,p in PAIRS if p.startswith('f102')]
    herbs, targets = zip(*pairs)
    assignments = sorted(set(itertools.permutations(targets)))
    def evaluate(assignment):
        return mean(sim[h,p] for h,p in zip(herbs,assignment))
    return test_row(edition, 'within_f102_exact', len(pairs), evaluate(targets),
                    [evaluate(a) for a in assignments], True)


def split_leaf(page):
    m = re.fullmatch(r'f(\d+)([rv])', page)
    return m.groups() if m else (None,None)


def control_candidates(meta, herbs):
    # Treat an observed leaf as a unit, so f48r/f48v stay together. The two
    # sides of every chosen alternative must have the same original covariates.
    blocks = defaultdict(list)
    for _, h, p in PAIRS:
        leaf, side = split_leaf(h)
        blocks[leaf].append((h,side,p))
    eligible = {}
    for old, members in blocks.items():
        candidates = set(split_leaf(h)[0] for h in herbs) - {None}
        def valid(leaf):
            for h, side, _ in members:
                new = f'f{leaf}{side}'
                if new not in herbs or any(meta[h].get(k)!=meta[new].get(k)
                                           for k in ('Q','H','L')):
                    return False
            return True
        eligible[old] = sorted((n for n in candidates if valid(n)),key=int)
    return blocks,eligible


def all_nine(sim, edition, blocks, eligible):
    # Rejection of repeated leaves makes each admissible ordered assignment
    # equally likely and preserves the eight distinct source leaves in every run.
    rng = random.Random(SEED)
    null = []
    while len(null)<REPLICATES:
        assignment={old:rng.choice(eligible[old]) for old in blocks}
        if len(set(assignment.values())) != len(assignment):
            continue
        null.append(mean(sim[f'f{assignment[old]}{side}',p] for old in blocks
                         for _,side,p in blocks[old]))
    observed = mean(sim[h,p] for _,h,p in PAIRS)
    return test_row(edition, 'all_nine_matched_herbal_controls', len(PAIRS),
                    observed, null, False)


def list_pairs(edition,sim,df,herbs,pharma,words,bigrams,eligible):
    rows = []
    for frag,h,p in PAIRS:
        shared = set(words[h]) & set(words[p])
        shared_bigrams = sorted(bigrams[h] & bigrams[p])
        rank = 1+sum(sim[h,q]>sim[h,p]+1e-12 for q in pharma)
        rare = sorted(shared,key=lambda w:(df[w],w))
        leaf,side=split_leaf(h)
        rows.append({'edition':edition,'fragment':frag,'herbal_page':h,
                     'pharmaceutical_panel':p,'cosine':round(sim[h,p],6),
                     'panel_rank':rank,'total_candidate_panels':len(pharma),
                     'eligible_herbal_control_leaves':len(eligible[leaf]),
                     'shared_distinct_words':len(shared),
                     'five_lowest_document_frequency_words_with_df':
                         ' | '.join(f'{w} ({df[w]})' for w in rare[:5]),
                     'shared_words_all':' '.join(sorted(shared)),
                     'within_line_bigrams_all':' | '.join(' '.join(b) for b in shared_bigrams)})
    return rows


def cross_checks(edition, meta, words, bigrams, herb_pages, vectors):
    phrase_rows = []
    paired = set()
    for _, h, p in PAIRS:
        for gram in bigrams[h] & bigrams[p]:
            paired.add(gram)
    for gram in sorted(paired):
        containing = [p for p in words if gram in bigrams[p]]
        phrase_rows.append({'edition':edition,'shared_bigram':' '.join(gram),
                            'paragraph_panels':len(containing),
                            'herbal_panels':sum(meta[p]['I']=='H' for p in containing),
                            'pharmaceutical_panels':sum(meta[p]['I']=='P' for p in containing),
                            'all_panels':' '.join(containing)})
    # Stolfi's additional visual correspondence is within the herbal section.
    # Each direction uses controls with the handwriting and variety of the target.
    herbal_rows = []
    for a, b in [('f39r','f95r2'),('f95r2','f39r')]:
        candidates = [p for p in herb_pages
                      if all(meta[p].get(k)==meta[b].get(k) for k in ('H','L'))]
        sims = {p:sum(v*vectors[p].get(t,0) for t,v in vectors[a].items())
                for p in candidates}
        herbal_rows.append({'edition':edition,'source':a,'target':b,
                            'cosine':round(sims[b],6),'eligible_target_panels':len(candidates),
                            'rank':1+sum(x>sims[b]+1e-12 for x in sims.values()),
                            'shared_within_line_bigrams':len(bigrams[a] & bigrams[b]),
                            'shared_words_all':' '.join(sorted(words[a].keys() & words[b].keys()))})
    return phrase_rows, herbal_rows


def write_csv(path, rows):
    with path.open('w', newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('input',type=Path)
    arg.add_argument('output',type=Path)
    args=arg.parse_args()
    tests, pairs, phrases, herbal=[],[],[],[]
    for edition in SOURCES:
        meta, words, bigrams = read_pages(args.input / edition)
        sim,df,herbs,pharma,vectors=scores(meta,words)
        phrase_rows, herbal_rows = cross_checks(edition,meta,words,bigrams,herbs,vectors)
        phrases.extend(phrase_rows)
        herbal.extend(herbal_rows)
        blocks,eligible=control_candidates(meta,herbs)
        tests.extend([within_f102(sim,edition),all_nine(sim,edition,blocks,eligible)])
        pairs.extend(list_pairs(edition,sim,df,herbs,pharma,words,bigrams,eligible))
    args.output.mkdir(parents=True,exist_ok=True)
    write_csv(args.output/'plant-prose-controls.csv',tests)
    write_csv(args.output/'plant-prose-pairs.csv',pairs)
    write_csv(args.output/'shared-bigram-locations.csv',phrases)
    write_csv(args.output/'herbal-to-herbal-pair.csv',herbal)


if __name__=='__main__':
    main()
