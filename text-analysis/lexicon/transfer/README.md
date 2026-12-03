# Do words with similar textual neighbors occur beside similarly colored drawings?

**The textual neighborhoods did not predict the amount of blue in unseen herbal illustrations.** The test counted color on 120 single-face herbal scans. It scored the 118 faces with both a Currier language and a scribal hand assignment, covering 61 numbered leaves. The result concerns one visible feature of plant drawings. It places no general bound on the semantic information the text may contain. [Design fixed before scoring](PROTOCOL.md) · [All image measurements and source links](image-counts.csv)

On one set of quires we found words used in similar immediate textual environments. On the opposite set, we asked whether a word’s three closest neighbors predicted the amount of blue in the illustrations beside its occurrences. A neighbor's visual score and the target word's visual score always came from **different leaves**. We then reversed the quires. The procedure used whole-word identities and adjacent word order for training. An alternative predicted from the three words closest in training frequency. Earlier experiments tested broad section recognition and whether an illustrated plant fragment shared vocabulary with its supposed full-plant counterpart. [Earlier section classifier](../../corpus/section-spelling.md) · [Earlier plant comparisons](../../patterns/plant/README.md)

| Mean rank correlation on held-out leaves | Textual neighbors | Frequency neighbors | Gain | Training line shuffle p | Image shuffle p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zandbergen–Landini | −0.065 | +0.073 | −0.139 | .595 | .945 |
| Takahashi | −0.101 | −0.016 | −0.085 | .880 | .840 |
| Artificial text with a planted correspondence | +0.770 | −0.158 | +0.928 | .005 | .010 |

Each real-edition average gives equal weight to four comparisons. Odd quires yielded 129 or 132 eligible target types, even quires 106 or 103, respectively. We centered page color within quire, Currier language and hand. The first randomization kept the complete training vocabulary of every line segment and shuffled its order before refitting. The second exchanged held-out face scores within their original quire, language and hand. The one-sided values compare the gain over frequency with 199 randomized gains. They test for **better** prediction. The positive control used invented word identities with known class-specific contexts and unseen panels with known class-specific frequencies. Strong planted structure was recoverable. [Four directional scores](fold-scores.csv) · [Control distributions and tails](controls.csv)

## A plausible-looking pair and a failure

On odd held-out quires, the three neighbors for EVA `dor` include both `otol` and `opchdy` in each edition. This was the strongest supporting example by the smaller of the two editions’ absolute-error improvements when requiring at least three leaves per half, correct direction in both halves and both editions, and an improvement over frequency in each. This selection was made after scoring. In Zandbergen–Landini the even-leaf visual score was −0.299 and the odd-leaf score +0.531, with predictions of −0.154 and +0.525. In Takahashi the scores were −0.299 and +0.378, with predictions of −0.144 and +0.253. These are standardized deviations from comparable pages. The sign of the word’s association reversed between leaf halves. [Every tested word](predictions.csv) · [Each neighbor’s contribution and support](neighbors.csv)

Both editions record `dor` at f2v.5, f2v.6 and f6v.19. The first page has a large green leaf and **zero** blue-dominant pixels in the measured region. The second has pointed leaves and several round blue-edged heads, with **6,402** qualifying pixels, or 72.17 per 10,000. Both pages belong to quire 1, Currier A and hand 1. The term therefore supplies no straightforward name for blue or for the pictured heads. [Side-by-side scans with measured regions](dor-faces.jpg) · [Yale f2v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006079) · [Yale f6v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006087)

The two editions also agreed exactly on the three neighbors of `shedy` when testing even quires: `chedy`, `sheedy`, `shey`. It had 263 training appearances in each edition and occurred on three distinct test leaves in each half. Both editions gave `shedy` the same held-out visual scores, +0.572 and −0.633. Both predicted the wrong sign on both halves. Shared textual surroundings can identify related-looking spellings without predicting this feature of their illustrations. [Test-page exposures](test-exposures.csv)

## Measurement and scope

“Blue” is a visible property of the supplied digital scan. A pixel qualified if its blue channel exceeded red by at least 20, exceeded green by at least 8 and reached at least 50 on the 0–255 scale. The fixed central rectangle spans 15–85% of image width and 10–85% of height. The measure records all qualifying pixels there, whether they belong to a flower, leaf, ornament, show-through or scanning artifact. Thirty-one of the 120 measured faces contained zero qualifying pixels. Folios f65r and f65v have no Currier assignment and were excluded from prediction. Each counted presence is a word occurring somewhere in a paragraph on that face. Individual plants, colors named in a text, and attachment to a particular nearby stroke remain unresolved. The two editions share the manuscript and the pictures. Several strata contain few faces, and both faces of a leaf can enter the image randomization separately.

## Reproduce

The analysis runs offline with Python and NumPy, using the repository’s two checksum-pinned transcriptions and the included image measurements. Recounting the original JPEG raster in the pinned facsimile also requires Pillow and PyMuPDF. The two example counts were independently verified pixel by pixel. Values are rounded at twelve decimal places before assigning rank ties so equivalent averages from different addition orders receive equal ranks. [Analysis script](transfer.py) · [Image comparison script](draw_examples.py)

```sh
python -B text-analysis/lexicon/transfer/transfer.py --output /tmp/word-context-transfer --recount-images
python -B text-analysis/lexicon/transfer/draw_examples.py --output /tmp/word-context-transfer/dor-faces.jpg
```
