# Voynich word atlas and association database

Which written forms recur, what comes before and after them, and can those patterns identify a meaning? The atlas indexes each surviving transcribed position in two editions, attaches its original line and scan, and lets you compare different sources of resemblance. The historical tests below show how far those links have taken us.

**[Download the offline word explorer](https://github.com/karimifarzam/Voynich-Manuscript/raw/refs/heads/main/text-analysis/lexicon/explorer/word-explorer.zip)** and open the HTML file inside the ZIP in a browser. Enter `daiin`, `qokedy` or any EVA spelling. Select an edition to see the count, glyph order, every folio panel, words on either side and all original positions. Open a Yale link to examine the manuscript. The explorer searches locally. The [vector query](VECTORS.md) adds exact cosine similarity, named feature weights and JSON export. [Concordance and SQL](INDEX.md) · [Research plan and historical precedents](METHODS.md)

For the current Hebrew and Kabbalah investigation, see the [language-ranking evidence](../../research/hypothesis/hebrew-and-labels.md#1-does-the-language-ranking-identify-hebrew), the [label and plant-word counts](../../research/hypothesis/hebrew-and-labels.md#3-how-much-of-the-text-is-a-one-off-label) and the [complete census by edition](../corpus/label-census.csv).

## How many forms repeat?

“Word” here means an editorial group of glyphs. The census covers all text layouts, including running text, captions, rings and radial writing. The counts below use plain, unflagged readings. The database preserves flagged and alternative readings for inspection. A folio panel can be part of a foldout, so panel counts differ from the number of PDF images.

| Transcription | Counted occurrences | Distinct forms | Seen once | Seen at least twice | Forms on multiple panels | Occurrences of repeated forms |
|---|---:|---:|---:|---:|---:|---:|
| Takahashi (IT) | 37,759 | 8,026 | 5,527 | **2,499** | 2,471 | 32,232 (85.4%) |
| Zandbergen–Landini (ZL), splitting doubtful spaces | 37,608 | 7,457 | 5,056 | **2,401** | 2,381 | 32,552 (86.6%) |
| ZL, joining doubtful spaces | 34,867 | 8,499 | 6,060 | **2,439** | 2,414 | 28,807 (82.6%) |

Most positions belong to a repeated form; most distinct spellings occur once. ZL and IT share 6,224 exact clean spellings under the split interpretation. They represent the same manuscript. [Counts and denominators](index-data/recurrence-summary.csv) · [Entire frequency spectrum](index-data/frequency-spectrum.csv) · [Cross-edition overlap](index-data/shared-vocabulary.csv)

| Spelling | ZL count | ZL panels | IT count | IT panels |
|---|---:|---:|---:|---:|
| daiin | 847 | 206 | 863 | 205 |
| ol | 556 | 130 | 537 | 130 |
| aiin | 504 | 130 | 469 | 125 |
| chedy | 502 | 85 | 501 | 86 |
| shedy | 434 | 73 | 426 | 73 |
| chol | 393 | 149 | 396 | 151 |

`aiin` and `chedy` have almost identical ZL totals but appear on 130 and 85 panels respectively. A count and a distribution answer different questions. The [top-40 table](frequent-forms.csv) lists every panel and its count for each of the 40 most frequent forms per edition. The [full word–panel table](index-data/word-pages.csv.gz) and the [offline explorer](explorer/word-explorer.html) cover every form.

![Occurrences per thousand clean tokens by illustration section for the eight most frequent ZL forms.](section-frequencies.png)

The profile of `shedy` is an example of what a provisional semantic clue looks like. Its rate is **35.0 per thousand** in the bathing section and **3.3 per thousand** in the herbal section. `daiin` shows the opposite tendency, **12.9** versus **41.6**. These differences nominate possible relationships with the illustrated subjects. Vocabulary, hand and section also vary together. A successful identification would predict something specific inside a new illustration or text passage. [Section denominators and rates](section-frequencies.csv) · [Direct image test](transfer/README.md)

## How do the glyphs and words fit together?

* **Order inside a word.** The database groups EVA bench forms such as `ch` and `sh` as single analytical units and preserves their literal transcription. In ZL, 5,266 of 5,297 `q` units begin a group, and 5,979 of 6,064 `n` units end one. The index includes every internal 1-, 2- and 3-unit sequence, the ordered units of each word, and all its locations. These units have no established sound values. [Glyph counts](index-data/glyph-statistics.csv) · [Ordered sequences](index-data/glyph-ngrams.csv.gz)
* **Order between words.** A pair’s more frequent direction in the even quires predicted its direction at 60.1% of eligible held-out IT sites and 56.5% of ZL sites. Both exceed the baseline using each word’s average position on a line. Training support covered 5.6% and 4.5% of the otherwise eligible odd-quire sites. For `or aiin`, IT gives 19 examples in the predicted direction and four in reverse on the held-out quires. [All pair counts, failures and reversal controls](order/README.md)
* **An example vector.** ZL has 275 clean `qokedy` tokens across 63 panels, including six on f26r and three on f26v. Its units are `q o k e d y`. Across clear spaces it directly follows `shedy` 20 times and precedes `qokeedy` 14 times. The context vector places `qokeedy` nearest (cosine .707); much of their overlap comes from the bathing section, quire 13 and the attributed hand. Using only immediate neighboring words, with all page and glyph features removed, still puts `qokeedy` first in both editions (.358 ZL, .361 IT). The nearest neighbor of `shedy` under the same rule is `chedy` in both editions (.433 ZL, .436 IT). Both can follow `qol` and precede `qokedy`. That gives us a specific pair to examine for a shared writing or grammatical role. [Feature dictionary and example queries](VECTORS.md)
* **Spacing at exact glyph pairs.** Compare the gap between the same left and right symbols at independently located positions. Two superficially promising controls actually contain `sh` where the disputed position has `ch`. Adjacent lines supply genuine `l–ch` comparisons. On f78v and f81v two blinded AI readers found the disputed interval narrower in both matched comparisons. On a different pair, `r–a`, all four same-face comparisons using Gheuens’s human measurements went the same way. Only three faces supplied matches (exact two-sided reference .333). [Matched-site study](spacing/README.md) · [Earlier human survey and images](../boundaries/reader-spaces/video-walkthrough.md)

## Can a proposed meaning predict new evidence?

| Test | What happened |
|---|---|
| **Identify six concealed Latin words.** Train on one half of Alberti, test on the other half and then on Peter of Eboli. | Neighbor profiles recovered *et, in, non* and *de* as first choices in Alberti. None of the six reached the top five in the medieval book of baths. None of the six Voynich probes had the same first candidate across all editions and quire halves. [All candidates and randomized controls](role/README.md) |
| **Use medieval planetary tables to identify zodiac labels.** Learn five proposed planet words from six signs and predict the labels on Scorpio and Sagittarius. | The proposed spelling `otalsar` for Mars supplied no held-out exact label. Across all five candidates, both transcriptions scored below the mean over 900 rotations of the historical sequence. Both recovered planted names perfectly. These results reject the tested fixed-name reading. [Planetary tables, historical sources and all tested positions](anchors/README.md) |
| **Predict a visible feature from neighboring words.** Train on one set of quires and test on herbal illustrations from the other. | On 118 herbal faces, textual neighbors were poorer predictors of blue-dominant pixel area than frequency-matched neighbors in both editions. Both transcribe `dor` on f2v, with zero qualifying pixels in the measured region, and f6v, with 6,402. A planted association was recovered. [Illustrated comparison and all predictions](transfer/README.md) |

## A path toward a reading

A recurring sequence can support a prediction about order today. A lexical reading requires a second, independent link between the script and a meaning. Successful decipherments obtained that link from place-names, bilingual names, a counted object beside a sign, or a word read consistently in a new document. The methodological precedent for comparing Voynich sections by word distribution is Montemurro and Zanette’s 2013 study. This release keeps the clues that agree and the predictions that fail in the same evidence trail. [Historical cases and research plan](METHODS.md) · [Montemurro and Zanette](https://doi.org/10.1371/journal.pone.0066344)

For the next independent test, select a second, readable medieval illustrated corpus, identify a set of object or quantity labels from its images alone, and require the association procedure to recover those known labels on unseen leaves before applying it to Voynich figures. Freeze the proposed correspondence, its tolerance for spelling variants, the admissible alternatives and the held-out diagrams. Publish each attempted reading and each counterexample. The present cross-author Latin and zodiac trials show where this plan can fail.

To check the released data, run `python text-analysis/lexicon/verify.py` and `python scripts/reproduce.py all` from the repository root. The [reproduction guide](../../research/REPRODUCING.md) describes dependencies and optional image remeasurement.
