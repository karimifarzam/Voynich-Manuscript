# What separates two words changes how they depend on each other

The earlier study found that a spelling beginning with `qo` follows a word ending in `y` more often than the same base spelling without the `q`. Here the overall association between the last and first signs is strongest across narrow spaces. Its estimate is close to zero across drawings and line breaks. The specific `y`–`q` contrast remains detectable at some wider spaces.

| Between the two words | Information shared by the last sign and the next first sign | `q` after a word ending in `y` | `q` after any other ending |
|---|---|---|---|
| A doubtful, very narrow space | 0.50 bits (0.45 to 0.53) | 8.2% | 1.0% |
| A clear space | 0.17 bits (0.15 to 0.18) | 29.6% | 8.2% |
| A drawing that interrupts the line | 0.00 bits (−0.03 to 0.04) | 4.1% | 2.5% |
| A line break inside a paragraph | −0.01 bits (−0.02 to 0.01) | 16.2% | 14.4% |
| A paragraph break | 0.02 bits (−0.03 to 0.09) | 5.0% | 4.0% |

Zandbergen–Landini edition, 31,991 pairs of neighbouring words in paragraph text. Ranges are 95% intervals from resampling whole pages. The Takahashi edition gives 0.18, 0.02, −0.00 and 0.02 bits for the last four rows. [Full table](junction-by-boundary.csv)

"Shared information" is the mutual information between the last sign of one word and the first sign of the next, minus the value obtained after shuffling the second words among the pairs of the same page. A sign is one EVA character, except that `ch`, `sh`, `cth`, `ckh`, `cph` and `cfh` count as one. EVA is a way of typing the shapes. It assigns no sounds.

## Browse the spacing studies

| Question | Evidence |
|---|---|
| How do readers decide where words divide? | [Reader survey matched to the scans](reader-spaces/README.md) · [Stroke measurements at disputed boundaries](stroke-endpoints/README.md) · [Disputed spaces against agreed spaces between the same glyphs](matched-pairs/README.md) |
| How large are the ink gaps themselves? | [Six-page pilot](ink/README.md) · [Two-reader audit on another six folios](ink-width/README.md) · [Tightest and widest spaces on the same line](line-width/README.md) |
| Does a relation survive on new examples? | [Gap widths for held-out glyph pairs](shape-transfer/README.md) · [Word position across gatherings](placement-transfer/README.md) · [Unseen spelling combinations](productivity/README.md) |
| Which properties can a model reproduce? | [Generator and boundary patterns](generator-notes.md) · [Predictions by gap width](width-model/README.md) · [Local copying](copying-notes.md) |
| What happens in a text with a known message? | [Published generator comparison](published-generator-notes.md) · [Layout and message-recovery controls](message-controls/README.md) |
| What changes across drawings and lines? | [Spelling variants](variant-notes.md) · [Vertical position](vertical-notes.md) |

The [spacing report](../../publications/pdf/spacing-study.pdf) places these experiments alongside the reader survey. For the project’s interpretations and guides, see the [research overview](../../README.md).

## Prior work

Currier described the dependence in 1976, Reddy and Knight measured it in 2011, and Smith and Ponzi tabulated the favoured and avoided pairs in 2019. Rozanova and Temerev found narrower word-box gaps and word-internal patterns at doubtful spaces. Their tested generators and Schwartz’s model missed the overall edge association. Caniatti and Claude reported weaker dependence across line breaks and drawings and rare `qo` on labels. Their paper identifies a possible transcription effect at drawings and their repository is private.

This folder is an independent, public replication of those boundary results on the two checksum-verified editions kept here. It adds two measurements that use positions on the page images, and a prediction test on unseen quires. [Sources](../../research/knowledge-base/05-word-boundaries-and-models.md)

## 1. The dependence fades with distance on the page

The transliterations record a space or a drawing. They do not record how wide a space is. The voynichese.com project attached every transcribed word to a rectangle on the page image. Aligning those rectangles with the Takahashi edition locates 98.1% of its words and gives a measured gap for 29,287 pairs. One EVA character is about 9 pixels wide in these coordinates, which sit on a 3-pixel grid.

| Measured gap | Pairs | Shared information | Odds ratio of `q` after `y` |
|---|---|---|---|
| 0 pixels | 3,340 | 0.45 bits | 7.2 |
| 3 | 7,107 | 0.29 | 7.2 |
| 6 | 8,612 | 0.14 | 4.6 |
| 9 | 5,645 | 0.06 | 3.4 |
| 12 | 2,116 | 0.06 | 2.9 |
| 15 to 18 | 682 | −0.00 (p = 0.61) | 1.8 |
| Drawing, under 45 | 357 | 0.01 (p = 0.31) | 1.5 |
| Drawing, 45 or more | 397 | −0.01 (p = 0.65) | 1.4 |

At clear or doubtful spaces 15–18 pixels wide, the overall measure stays close to its shuffled baseline. For the specific `y`–`q` pair, the share beginning with `q` is still higher after `y` by 4.4 percentage points in Takahashi (95% page-bootstrap interval 0.6–8.8) and 5.2 in Zandbergen–Landini (0.3–9.5). The smaller drawing samples leave room for weaker effects. Distance, glyph shape and drawing placement can covary. [Table](junction-by-distance.csv) · [Coverage](distance-coverage.csv)

The shapes beside a space affect its measured width because a plume or tall stem moves the edge of a word rectangle. A model adjusts for the average contribution of each ending and opening separately. Across 75 pair types, the remaining gap correlates with how often the pair occurs relative to chance (−0.61, 1,000 shuffles, p = 0.001). Each doubling of relative frequency accompanies about half a pixel less space. Pair-specific geometry and the construction of the boxes could contribute to the residual. [Summary](pair-gap-summary.csv) · [Every pair](pair-gaps.csv)

## 2. Word-edge associations at the recorded boundaries

The displacement test asks whether the recorded boundaries could be shifted along the text without changing the word-edge pattern. Each page keeps its words in order. A random offset moves its sequence of drawing gaps, line breaks and other boundaries to different pairs of neighbours.

| Boundary | Real layout | 400 displaced layouts | Displaced at or below real |
|---|---|---|---|
| Drawing gap | 0.14 bits | 0.30 (0.25 to 0.36) | 0 |
| Line break | 0.04 | 0.22 (0.20 to 0.25) | 0 |
| Paragraph break | 0.17 | 0.39 (0.31 to 0.46) | 0 |

These are uncorrected mutual-information estimates. For each boundary class shown, the real value lies below all 400 shifted-layout values. The recorded boundaries therefore align with distinctive word edges. Lineation inherited from an exemplar, breaks chosen at phrase boundaries, and spelling choices made at the page are all compatible with such an alignment. [Table](layout-displacement.csv) · [Same-line comparison](junction-gap-matched.csv)

Latin prose poured into the manuscript's lines shows a weak dependence that does not respect the layout, as expected. Its small classes are too noisy to carry weight. [Latin control](junction-latin-control.csv)

## 3. Three kinds of start, three sets of openings

A word can lack a close left neighbour in four ways, and each behaves differently. The table gives the share of `o` + gallows openings (`ok`, `ot`, `op`, `of`) that carry an initial `q`.

| Where the word stands | With `q` | Share |
|---|---|---|
| After a clear space, previous word ends in `y` | 2,767 of 4,282 | 65% |
| After a clear space, previous word ends otherwise | 946 of 3,051 | 31% |
| At the start of a line | 387 of 574 | 67% |
| Directly after a drawing | 22 of 151 | 15% |
| Label beside a zodiac figure | 1 of 168 | 1% |
| Label beside a plant fragment | 0 of 70 | 0% |

Line starts are rich in `q`. Successive lines also avoid opening alike: the same opening follows itself 186 times against 349 expected from shuffled line order, and `q` after `q` 18 times against 63. A word after a drawing shares the `y`, `d` and `s` openings of a line start but almost never opens with `q` or a gallows. Labels are barer still. The preprint cited above describes words after a drawing as beginning like line starts. On `q` and on gallows they do the opposite. [Openings](openings-by-context.csv) · [Endings](closings-by-context.csv) · [`q` shares](q-share-by-context.csv) · [Line starts](line-start-repeats.csv)

Words before a drawing are short (3.8 signs against 4.6 in mid-line) and often end in `d` or `s`, like line ends. They lack the line-end `m` (2% against 17%), which belongs to the right margin alone.

## 4. Predicting `q` on unseen quires

This runs the first follow-up proposed in the research handoff. A word is eligible when it begins with `o` or `qo` and both spellings occur in the training quires. Each quire is held out in turn.

| Model | Bits per word | Gain over the spelling baseline |
|---|---|---|
| The spelling's own `q` rate | 0.922 | |
| + position on the page | 0.912 | 0.010 (0.006 to 0.014) |
| + last sign of the left neighbour | 0.827 | 0.095 (0.080 to 0.110) |
| + opening of the line above | 0.822 | 0.100 (0.086 to 0.114) |

9,436 words on 202 pages, Zandbergen–Landini. The Takahashi edition gives 0.100 as well. The gain is positive in 14 of 15 held-out quires, with an interval clear of zero in nine, and in each of hands 1, 2, 3 and 5 (0.08 to 0.12 bits). The gain remains 0.106 after removing words identical to, or one edit from, their left neighbour. Other forms of repetition remain possible. [Pooled](q-held-out.csv) · [By quire](q-held-out-by-quire.csv) · [By hand](q-held-out-by-hand.csv) · [Fitted effects](q-context-effects.csv)

The same model scores labels. Treated as words after a drawing, 250 eligible labels should include 33 with `q`. Treated as line starts they should include 142. Six do. Labels are the extreme case of a word with nothing beside it. [Label scores](q-labels.csv)

Layout explains about a tenth of the choice. Most of the uncertainty about `q` remains, so the sign is conditioned by its surroundings without being determined by them.

## 5. Predictive value of word endings at different boundaries

The ending study found that `-dy`, `-ey` and `-ol` help predict the following word. Inside a line these endings share 0.023 excess bits with the next word (p = 0.002). Across a line break the estimate is −0.001 bits (p = 0.52). These estimates describe a line-sensitive association. Identifying a grammatical role would require independent evidence about how words and lines were formed. [Table](ending-reach.csv)

## 6. The earlier label lookups stay null

The corpus study looked up each plant-fragment label verbatim in the paragraphs of its own panel: 13 of 164 were found, against 12 expected when paragraph vocabularies are shuffled among the panels of a leaf. Labels drop the initial `q` that the same spelling often carries in running text, so a verbatim lookup could miss real matches. With an initial `q` ignored on both sides, 16 are found against 15.25 expected (p = 0.42). The Takahashi edition gives 14 against 13.25. The null does not come from the missing `q`. [Table](labels-without-q.csv)

## What this supports

- Layout and the preceding ending help predict `q` on held-out quires. A sign can have a fixed reading and still have context-dependent frequencies.
- The observed boundaries give a different pattern from random cyclic shifts of those boundaries within pages. The test leaves the timing and purpose of the line breaks open.
- A meaningful text, a context-sensitive encoding and a procedure that generates word-like strings can each give rise to positional patterns. Reproducing an observed statistic establishes that a procedure can produce it. The manuscript’s meaning requires separate evidence.

## Limits

- The rectangles come from a third reading of the page, made semi-automatically by the voynichese.com project, and are quantised to 3 pixels. They are not ink measurements.
- Drawing gaps are few (681) and three quarters lie in herbal Currier A. In Currier B the 205 gaps leave room for a residual of up to 0.12 bits.
- The two editions describe one manuscript. Their agreement tests sensitivity to transcription.
- The analysis was designed after seeing the data. The quire-held-out prediction and the displacement test are the parts least exposed to that.

## Reproduce

```sh
python scripts/reproduce.py junction      # boundary classes, displacement, endings, Latin control
python scripts/reproduce.py distance      # measured gaps and pair spacing
python scripts/reproduce.py registers     # openings, endings and q share by context
python scripts/reproduce.py predict-q     # held-out quires and labels
python scripts/reproduce.py labels-q      # label lookup with the initial q ignored
```

`ivtff.py` reads the two editions and keeps separators, line positions, paragraph marks and page variables. `common.py` holds the shuffle and resampling routines. NumPy is the only dependency. Seeds are fixed. Word rectangles are in [inputs/geometry](../../inputs/geometry), with their licence and provenance.

The [mechanism study](../../research/MECHANISMS.md) extends the tests with fitted models, the public read-back fixture and direct controls on layout.

## Files in this folder

The tables sit beside the script that writes them. Each row is one replay command.

| Script | Replay name | Tables and notes |
|---|---|---|
| [junction.py](junction.py) | `junction` | [By kind of boundary](junction-by-boundary.csv) · [Gap-matched](junction-gap-matched.csv) · [Latin control](junction-latin-control.csv) · [Pairs](junction-pairs.csv) · [Reach of endings](ending-reach.csv) · [Layout displacement](layout-displacement.csv) |
| [distance.py](distance.py) | `distance` | [By measured distance](junction-by-distance.csv) · [Coverage](distance-coverage.csv) · [Pair gaps](pair-gaps.csv) and [summary](pair-gap-summary.csv) · [Separator widths](separator-widths.csv) |
| [registers.py](registers.py) | `registers` | [Openings](openings-by-context.csv) and [closings](closings-by-context.csv) by context · [Opening distances](opening-distances.csv) · [Share of `q`](q-share-by-context.csv) · [Repeats at line starts](line-start-repeats.csv) |
| [predict_q.py](predict_q.py) | `predict-q` | [Held-out result](q-held-out.csv), [by quire](q-held-out-by-quire.csv) and [by hand](q-held-out-by-hand.csv) · [Context effects](q-context-effects.csv) · [Labels](q-labels.csv) |
| [labels_revisited.py](labels_revisited.py) | `labels-q` | [Label lookup with `q` ignored](labels-without-q.csv) |
| [generator.py](generator.py) | `layout-generator` | [Notes](generator-notes.md) · [Metrics](generator-metrics.csv) · [Controls](generator-controls.csv) · [Examples](generator-examples.csv) · [Quire split](generator-split.csv) |
| [published_generator.py](published_generator.py) | `published-generator` | [Notes](published-generator-notes.md) · [Word-edge scores](published-generator-edges.csv) |
| [copying.py](copying.py) | `copying` | [Notes](copying-notes.md) · [Rules](copying-rules.csv) · [Anchors](copying-anchors.csv) · [Passages](copying-passages.csv) · [Optimizer record](copying-optimizer.csv) |
| [variants.py](variants.py) | `variants` | [Notes](variant-notes.md) · [Tests](variant-tests.csv) · [Examples](variant-examples.csv) |
| [vertical.py](vertical.py) | `vertical` | [Notes](vertical-notes.md) · [Summary](vertical-summary.csv) · [Coverage](vertical-coverage.csv) · [Panels](vertical-panels.csv) · [Quires](vertical-quires.csv) |

[ivtff.py](ivtff.py) and [common.py](common.py) are shared code. Scripts across the repository import the reader, so it stays at this path. The eleven sub-folders are the later spacing studies listed under [Browse the spacing studies](#browse-the-spacing-studies).
