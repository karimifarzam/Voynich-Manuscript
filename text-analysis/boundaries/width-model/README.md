# What the word generator predicts as the gap widens

The original generator transmits too much information across large gaps between editorial rectangles. On 12–30 pixel gaps, the real odd-quire pages give 0.055 bits in Zandbergen–Landini and 0.050 in Takahashi. The generator gives 0.128 and 0.131. The even training quires already had weak links at those distances. The drift from the training manuscript to the held-out manuscript is too small to explain the error. [Even-quire measurements](width-model-training.csv) · [Odd-quire comparison](width-model-editorial.csv)

## Can the estimator itself create a wide-gap link?

The original generator estimates how often each opening follows a given ending at a given width. When a combination has few training examples, it draws on the considerably stronger association across all horizontal spaces. Even random small samples can contain apparent pairing preferences.

In a placebo, we broke the pairing between endings and openings across the widest gaps on the even training pages. Each page and separator class retained its opening frequencies. The complete word inventory and all other positions were undisturbed. Rebuilding the transition tables and generating the same blank odd pages still produced **0.075 and 0.072 bits** at wide gaps. For the 32 replicas the ranges between the 2.5th and 97.5th percentiles were 0.051–0.100 and 0.045–0.110. The placebo used eight separate training shuffles and four replicas per shuffle. It estimates what sparse tables, heterogeneous pages and the all-width prior can transmit together. It does not identify a unique cause of their contributions. [Placebo rows](width-model-editorial.csv)

A further training-only calculation helps locate the residual. For the wide band, uncorrected information in the pooled empirical table was 0.111 bits (ZL) and 0.131 (IT). The mean across 199 finite shuffled tables was 0.066 and 0.073. We also calculated the exact expected shuffled counts for each ending–opening cell, summing products of the margins within face and separator. Information in that expected table was only 0.014 and 0.016 bits. Averaging the statistics of many small tables and computing the statistic on their average table answer different questions. A randomly favourable cell can become a persistent rule when a generator repeatedly draws from one fitted table. The original sampler fell back from the width-conditioned cell on average in 6.7% and 5.7% of wide-band even-quire validation contexts. This measurement prevents attributing the whole residual to its fallback mechanism. [Training table diagnostics](width-model-training.csv)

## Training on even quires and generating the odd pages

We tested a modification that sometimes samples an opening without considering the preceding ending. That distribution is still specific to the separator and width. The other component is the original ending-sensitive model. In each of three editorial width bands, leave-one-even-quire-out validation selected the mix that gave the best predictive probability for a known next opening. Seven even quires contributed measured paragraph junctions. All even quires contributed to the final fit. The two editions independently chose the same three weights. No held-out odd-quire outcome or scanner-measured width entered the choice. See the protocol for what the preceding published results had already revealed. [Dated design](../../../research/protocols/width-model.md) · [Every candidate weight and loss](width-model-weights.csv)

| Edition and editorial width | Weight on previous ending | Even pages, observed bits | Odd pages, observed bits | Original generator | Modified generator |
|---|---:|---:|---:|---:|---:|
| ZL, up to 3 px | 0.80 | 0.358 | 0.359 | 0.361 | 0.220 |
| ZL, 6–9 px | 0.70 | 0.107 | 0.134 | 0.142 | 0.066 |
| ZL, 12–30 px | 0.45 | 0.044 | 0.055 | 0.128 | 0.035 |
| IT, up to 3 px | 0.80 | 0.354 | 0.355 | 0.362 | 0.221 |
| IT, 6–9 px | 0.70 | 0.098 | 0.124 | 0.122 | 0.060 |
| IT, 12–30 px | 0.45 | 0.057 | 0.050 | 0.131 | 0.032 |

The modified generator substantially reduced the wide-bin error and introduced larger errors at short and intermediate widths. Improving the predictive probability of a single observed opening need not improve the strength of association in a fully generated passage. During generation both branches condition only on the model's own words. Each begins with the same odd-quire skeleton, including its editorial widths, and the original whole-word sampler. A unit is the existing reader's EVA sign group. Bits are mutual information in excess of a within-page shuffle. Results for both frozen original models match all twelve previously published full-band scores and simulation intervals to six decimals. [Original study](../generator-notes.md)

## Independent ink measurements

The two image readers and the image masks yielded accepted measurements at 54 of 101 IT-eligible positions on the six registered faces (103 candidate positions). The accepted positions span eight lines. The two measurement-development faces supplied 8 junctions and the four validation faces supplied 46. Every retained position also has an aligned editorial rectangle. Physical ink gaps were withheld from model fitting and generation. The generator had its original editorial rectangle widths, making this a comparison of two width measurements at the same locations. [Measurements and decisions](../ink-width/widths.csv) · [Coverage by face](width-model-coverage.csv)

| Direct ink gap, in local line pitches | Accepted junctions | Observed y→q | Layout-only mean | Original generator mean | Modified generator mean | Conditional null, 95% count range |
|---|---:|---:|---:|---:|---:|---:|
| ≤0.25 | 0 | — | — | — | — | — |
| >0.25 through 0.50 | 23 | 2 | 1.44 | 2.91 | 2.31 | 0–2 |
| >0.50 | 31 | 2 | 2.31 | 2.66 | 2.50 | 1–4 |
| All | 54 | 4 | 3.75 | 5.56 | 4.81 | 1–5 |

Seventeen observed left edges ended in y and seven right edges began in q. The four observed y→q events all occurred on measurement-validation faces, where the original generator averaged 4.78. Over all six faces, the observed joint rate minus the original generator's mean was −2.9 percentage points (whole-face bootstrap interval −12.9 to +4.4). The closest ink band was empty. None of the direct bands reached the primary information test's minimum of 100 junctions and five faces. [Paired comparisons and marginal counts](width-model-direct.csv) · [Each registered slot](width-model-slots.csv)

Grouping these same sites by editorial rectangle instead puts 21, 27 and 6 in the three editorial bands. Expanding to all measurable paragraph junctions on the same six faces gives 392, 438 and 64. The first two expanded groups produced 0.437 and 0.133 observed bits, against 0.348 and 0.114 generated bits. Even this local expansion has too few wide junctions for the information comparison. [Expanded comparisons](width-model-editorial.csv)

### Does training enrichment change with the ink gap on the same line?

After seeing the empty closest bin, we added one exploratory comparison that uses all 54 accepted positions. The earlier line-width study supplied a fixed score learned from 14,967 even-quire IT ordinary junctions. It measures in bits how often an ending and opening occur together relative to their separate frequencies. The training score pools all eligible widths. We applied it to observed pairs and each of the 32 original free-running replicas, centered both gap and score within each writing line, and estimated their slope. A decline means that more enriched pairs lie closer together on a given line. [Scoring method](../line-width/compare.py) · [Exploratory design](../../../research/protocols/width-model.md)

| Direct measurements | Observed bits per pitch (face bootstrap interval) | Original generator mean (between-replica interval) | Observed minus generator (paired face bootstrap interval) |
|---|---:|---:|---:|
| All 54 sites, 8 lines, 6 faces | −0.277 (−0.867 to +0.828) | −0.288 (−1.206 to +0.774) | +0.010 (−0.567 to +0.900) |
| 46 validation sites, 6 lines, 4 faces | −0.466 (−1.017 to +0.416) | −0.329 (−1.311 to +0.894) | −0.137 (−0.684 to +0.632) |

The manuscript and model both gave a small pooled decline. Individual observed slopes ran from −1.971 on f33r.2 to +2.538 on f1r.1. Four rose and four fell, including one essentially flat slope of −0.0007 on f33r.1. Both pooled intervals include substantial effects in either direction. With only six faces, the data leave the direction and the size of the model discrepancy unresolved. Selection of legible, accepted gaps limits the comparison to this portion of the pages. [Every line and pooled result](width-model-trend.csv) · [Observed and mean generated score per position](width-model-slots.csv)

## Interpreting the uncertainty

For each direct bin or subgroup, the raw count is the number of accepted slots where the left token ends with EVA `y` and the right begins with EVA `q`. The corresponding generated counts are computed on exactly those positions, alongside both margins. Differences in joint frequencies can reflect differences in the incidence of either edge. The optional conditional comparison independently rearranges the two edges within face while keeping those margins fixed. For sparse samples it uses the exact convolution of the per-face hypergeometric distributions. A zero-width null range means the fixed margins already determine the count.

The paired rate interval resamples whole panels jointly with their observed outcomes and slot-level replica means, using 999 deterministic bootstrap draws. The exploratory slope intervals use 1,999 paired face resamples. We withhold the joint-rate interval below 25 slots or five panels. We withhold full edge information and its interval below 100 slots or five panels. Reported empirical intervals use 199 whole-panel bootstraps, each with four within-panel null shuffles. The point estimator retains the earlier 16 within-panel shuffles. The generated intervals use the 2.5th and 97.5th percentiles across the simulated manuscripts and hold the fit fixed. An interval from only five or six faces is descriptive; the layouts, selected lines and retained ink gaps are conditional.

## Reproduction

From the repository root run the following command. It requires the original transcriptions, the verified editorial rectangle file and the registered IT measurements in the companion ink-width directory. The code checks roster membership, input hashes through the shared readers, the real slot order and identity of the original width-aware generator when the mixture weight equals one.

```sh
python text-analysis/boundaries/width-model/compare.py --output build/width-model
```

The `--editorial-only` option rebuilds the rectangle comparisons and training tables without loading the direct measurement outcomes. Seven CSVs record training information, all cross-validation weights, the expanded editorial comparisons, exact direct comparisons, the 103-row slot audit, per-face coverage and the exploratory continuous within-line slopes. Each accepted position in the audit includes the real word pair, the first generated pair and the number of generated y→q events across all 32 replicas for each model. The frozen generator, word conventions and known limitations are described in its original report. [Original generator](../generator-notes.md) · [Measurement procedure](../../../research/protocols/ink-width.md)
