"""Ablate the EVA spelling eo in the existing section classifier; see the dated protocol."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

from analyze import SECTIONS, SOURCES, parse, read_source, write_csv


def counts_by_leaf(pages):
    leaves = defaultdict(Counter)
    for p in pages.values():
        v = p['vars']
        if v.get('L') == 'A' and v.get('H') == '1' and v['I'] in ('H', 'P') and p['prose']:
            leaves[v['Q'], p['leaf'], v['I']].update(p['prose'])
    keys = sorted(leaves, key=lambda k: int(k[1]))
    terms = sorted(set().union(*(leaves[k] for k in keys)))
    matrix = np.array([[leaves[k][w] for w in terms] for k in keys], dtype=np.int64)
    return keys, matrix, np.array(['eo' in w for w in terms])


def class_margins(matrix, is_pharma, blocks, rates_only=False):
    """Signed score, positive toward pharmaceutical. Class priors are equal."""
    if rates_only:
        scores = np.empty(len(blocks))
    else:
        norms = np.linalg.norm(matrix, axis=1)
        if (norms == 0).any():
            raise ValueError('Empty test leaf after word selection')
        unit_vectors = matrix / norms[:, None]
        similarities = unit_vectors @ unit_vectors.T
        scores = np.zeros(len(blocks))
    for b in np.unique(blocks):
        test = blocks == b
        for label, sign in [(False, -1), (True, 1)]:
            train = (~test) & (is_pharma == label)
            if not train.any():
                raise ValueError('An entire training class is absent')
            if rates_only:
                distances = abs(matrix[test] - matrix[train].mean())
                if not label:
                    scores[test] = distances
                else:
                    scores[test] -= distances
            else:
                # Cosine to a class centroid equals the summed similarities
                # divided by the norm of that class's summed unit vectors.
                norm = np.sqrt(similarities[np.ix_(train, train)].sum())
                scores[test] += sign * similarities[np.ix_(test, train)].sum(axis=1) / norm
    return scores


def correct_counts(margins, truth):
    predictions = margins > 0
    h, p = int((~predictions & ~truth).sum()), int((predictions & truth).sum())
    return h, p, (h / (~truth).sum() + p / truth.sum()) / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--inputs', type=Path)
    ap.add_argument('--output', type=Path, required=True)
    args = ap.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    results, predictions, controls, mixed = [], [], [], []
    for edition in SOURCES:
        raw = read_source(edition, args.inputs)
        for spacing in (['split', 'join'] if edition.startswith('ZL') else ['as transcribed']):
            keys, matrix, eo_cols = counts_by_leaf(parse(raw, split_commas=spacing != 'join'))
            pharma = np.array([k[2]=='P' for k in keys])
            quires = np.array([k[0] for k in keys])
            totals = matrix.sum(axis=1)
            eo = matrix[:, eo_cols].sum(axis=1)
            common = dict(edition=edition, spacing=spacing)
            for scheme, block in [('quire', quires), ('leaf', np.arange(len(keys)))]:
                for method, features in [('all', matrix), ('omit_eo', matrix[:, ~eo_cols]),
                                         ('eo_rate_only', eo / totals)]:
                    margins = class_margins(features, pharma, block, method == 'eo_rate_only')
                    herbal_hits, pharma_hits, score = correct_counts(margins, pharma)
                    results.append(dict(**common, holdout=scheme, method=method,
                                        herbal_correct=herbal_hits, herbal_n=int((~pharma).sum()),
                                        pharma_correct=pharma_hits, pharma_n=int(pharma.sum()),
                                        balanced_accuracy=round(score, 6)))
                    for (q, leaf, label), m, n, e in zip(keys, margins, totals, eo):
                        predictions.append(dict(**common, holdout=scheme, method=method, quire=q,
                                                leaf=leaf, true_class=SECTIONS[label], tokens=n, eo_tokens=e,
                                                pharma_margin=round(float(m), 7), predicted=SECTIONS['P' if m>0 else 'H']))
                    if scheme == 'quire':
                        sel = quires == 'O'
                        assert sel.sum()==4 and pharma[sel].sum()==2
                        # Distances beyond both training centroids can have the
                        # same theoretical margin. Count those ties at midrank.
                        values = np.round(margins[sel], 12)
                        ranks = [1 + (values < v).sum() + ((values == v).sum()-1)/2 for v in values]
                        true_stat = sum(np.array(ranks)[pharma[sel]])
                        ranksums = [ranks[i]+ranks[j] for i,j in combinations(range(4),2)]
                        mixed.append(dict(**common, method=method, pharma_rank_sum=true_stat,
                                          possible_assignments=len(ranksums), at_least_true=int(sum(s>=true_stat for s in ranksums)),
                                          true_pharma='88 89', ranked_low_to_high=' '.join(
                                              keys[i][1] for i in np.flatnonzero(sel)[np.argsort(values, kind='stable')])))
            rng = np.random.default_rng(120126)
            retained = totals - eo
            distribution = []
            for _ in range(199):
                sampled = np.stack([rng.multivariate_hypergeometric(row, int(n))
                                    for row,n in zip(matrix,retained)])
                distribution.append(correct_counts(class_margins(sampled, pharma, quires), pharma)[2])
            removal_score = correct_counts(class_margins(matrix[:,~eo_cols], pharma, quires), pharma)[2]
            controls.append(dict(**common, replicates=len(distribution), random_mean=round(float(np.mean(distribution)),6),
                                 random_p025=round(float(np.quantile(distribution,.025)),6),
                                 random_p975=round(float(np.quantile(distribution,.975)),6),
                                 omitted_eo_score=round(removal_score,6), random_at_or_below=int(sum(x<=removal_score for x in distribution))))
    for filename,rows in [('section-spelling-scores',results),('section-spelling-leaves',predictions),
                          ('section-spelling-controls',controls),('section-spelling-mixed-quire',mixed)]:
        write_csv(args.output / (filename+'.csv'),rows)


if __name__ == '__main__':
    main()
