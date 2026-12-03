# Can local copying explain the ending-to-next-word association?

A model that copies or edits either of the two preceding words improves prediction of the next word. It produces very little of the particular association between **-dy, -ey, -ol** and the following word on held-out stems and quires. In the more informative split, its expected matched score is 0.0010 bits per target against 0.0430 observed in ZL, and 0.0011 against 0.0350 in IT. These ratios (about 2% and 3%) compare scores under this model. They do not estimate the fraction of writing produced by copying. [Frozen protocol](../../research/protocols/copying.md) · [Matched scores](copying-anchors.csv)

| Edition | Train → test quires | Matched targets / stems | Observed excess | Expected from copying | Observed minus expected, panel interval |
|---|---|---:|---:|---:|---:|
| ZL | Even → odd | 245 / 12 | .0430 | .0010 | .0420 [.0224, .0656] |
| IT | Even → odd | 255 / 13 | .0350 | .0011 | .0338 [.0152, .0557] |
| ZL | Odd → even | 46 / 12 | .0190 | .0002 | .0187 [−.0039, .0479] |
| IT | Odd → even | 53 / 10 | .0117 | .0001 | .0116 [−.0034, .0323] |

All scores are bits per matched observation. Positive excess means the next-word category is more consistent with the model trained on the target's actual ending than with other endings from the same comparison cell. Centering uses the exact mean of all within-cell permutations. This accounts for the small differences from the earlier Monte Carlo estimates. The reverse split selects **-ey, -ol, -or**, has far fewer test tokens and gives an inconclusive shortfall. Results from the two editions concern the same physical pages. [Earlier held-out test](../decipherment/paradigms/role-tests.csv) · [Matched intervals](copying-anchors.csv)

## What the model learns and what it is given

Training uses clean transitions in training-parity paragraph lines. The generator either draws a word from the training illustration class's frequency distribution, or chooses the current or preceding word as a donor. Its choices include an unchanged repeat and 48 learned edits. A rewrite copies at least two characters and edits the beginning, end, or one internal character. If the rule cannot apply, it draws a fresh word. The model estimates weights jointly on whole-word next-token likelihood. The fitted probability mass on copy rules that can actually fire averages 4.3–4.5% on the primary even→odd matched contexts. Many proposed rules cannot fire on a given spelling, so the much larger raw branch weights in the rule table have no direct behavioral interpretation. [Fitted weights and rules](copying-rules.csv)

The primary test supplies the real conditioning word and preceding context. It evaluates only the predicted following word. Conditioning stems are excluded by hash from conditioning roles during training and are in entirely different quires at test. As in the earlier experiment, a withheld spelling can occur as the *outcome* of a training transition. The original tenable family, frequency bin and exchange-cell eligibility also depend on held-out target counts. This is a conditional test on attested alternatives. The choice of the eight frequent next words, the remaining OTHER bin, the score assigned to each ending/category combination, and all model parameters use training data alone. The study preserves the older parser and eligibility rules to recover the same test rows. A stem and an ending are EVA string pieces. [Earlier methods](../decipherment/paradigms/METHODS.txt) · [Code](copying.py)

The section-specific independent sampler, the copying mixture and the original ending classifier are all scored on the same nine categories and each edition's same reserved observations. Even→odd predictive log losses are .8063, .7924 and .7643 bits in ZL, and .8587, .8397 and .8078 in IT, respectively. Smaller values indicate a better forecast. The independent sampler produces zero expected matched ending effect by construction within the comparison cells. The classifier that explicitly learns the ending association produces .0281 and .0250 bits on the forward split, within sampling uncertainty of the observed effects. Copying therefore helps predict word identities without accounting for this reproducible contrast between endings. Its primary fitted-simulation 95% upper limits are .0217 and .0207 bits. Fit to the reverse split gives the copying model the lowest log loss of the three; the ending classifier's estimates on its small matched sample are unstable. [All model comparisons](copying-anchors.csv)

## Free-generated passages

Thirty versions of each test half were generated from fresh draws, including the first word of every line. The new passages keep panel/section/hand labels, line lengths and the locations where an interruption or unclean token resets the donor history. They receive no actual test-word seeds. The score is computed only where generated words independently hit the exact real reserved forms and matching cells. A surviving cell must contain two different endings in that replicate. Its shuffled expectation is recalculated from those generated observations. Cells of different sizes carry different weight from the anchored test.

| Edition, train → test | Real eligible forms | Median forms hit in correct cell | Median swappable cells / available | Median scored tokens | Median generated excess [2.5th, 97.5th percentile] |
|---|---:|---:|---:|---:|---:|
| ZL, even → odd | 25 | 15 | 12 / 27 | 105.5 | .0017 [−.0301, .0448] |
| IT, even → odd | 27 | 16 | 12 / 30 | 111 | −.0027 [−.0416, .0276] |
| ZL, odd → even | 24 | 10 | 4 / 14 | 18 | .0000 [−.0649, .1015] |
| IT, odd → even | 20 | 9 | 5 / 14 | 56 | .0076 [−.0848, .0450] |

The free passages usually give small scores but miss many cells, and their ranges are broad. The real forward ZL value lies inside this free-passage range. The stronger finding comes from holding the same real contexts fixed and predicting the following word on each of them. [All 120 free replicates](copying-passages.csv)

## Limits and reproduction

All four primary fits reached their prescribed 200 EM updates. A separately marked numerical sensitivity converged on the same training objective using 10–11 additional Newton steps. The expected forward effects became .00081 and .00097 bits, respectively. The conclusion is insensitive to that numerical issue. The panel intervals resample whole panels after computing the centered score, keeping the eligibility, cell contrasts and fitted model fixed. They do not allow for all uncertainty from training or for dependencies across panels. A copy process that consults a longer window, chooses a donor by a semantic or positional rule, performs compound edits, or explicitly selects the next opening by the previous ending remains open. This test supplies neither a grammatical category nor a reading of the words. [Optimizer diagnostic](copying-optimizer.csv)

From the repository root, with its pinned NumPy installed, run:

```sh
OPENBLAS_NUM_THREADS=1 python text-analysis/boundaries/copying.py --inputs transcriptions --output build/copying
```

The program verifies the original IVTFF input checksums and emits four CSV files. The default uses 999 conditional simulations and panel resamples and 30 free passages per edition and split. Fixed seeds and lexical tie-breaking make the run deterministic.
