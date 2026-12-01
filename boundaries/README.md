# What separates two words changes how they depend on each other

The earlier study in this repository found that a word beginning `qo` follows a word ending in `y` far more often than the same word without the `q` does. This folder asks where that dependence holds. The answer is narrow: it holds between two words written side by side with a small space between them, and nowhere else.

| Between the two words | Information shared by the last sign and the next first sign | `q` after a word ending in `y` | `q` after any other ending |
|---|---|---|---|
| A doubtful, very narrow space | 0.50 bits (0.45 to 0.53) | 8.2% | 1.0% |
| A clear space | 0.17 bits (0.15 to 0.18) | 29.6% | 8.2% |
| A drawing that interrupts the line | 0.00 bits (−0.03 to 0.04) | 4.1% | 2.5% |
| A line break inside a paragraph | −0.01 bits (−0.02 to 0.01) | 16.2% | 14.4% |
| A paragraph break | 0.02 bits (−0.03 to 0.09) | 5.0% | 4.0% |

Zandbergen–Landini edition, 31,991 pairs of neighbouring words in paragraph text. Ranges are 95% intervals from resampling whole pages. The Takahashi edition gives 0.18, 0.02, −0.00 and 0.02 bits for the last four rows. [Full table](junction-by-boundary.csv)

"Shared information" is the mutual information between the last sign of one word and the first sign of the next, minus the value obtained after shuffling the second words among the pairs of the same page. A sign is one EVA character, except that `ch`, `sh`, `cth`, `ckh`, `cph` and `cfh` count as one. EVA is a way of typing the shapes. It assigns no sounds.

## Prior work

The dependence itself is old knowledge. Currier described it in 1976, Reddy and Knight measured it in 2011, and Smith and Ponzi tabulated the favoured and avoided pairs in 2019. Three 2026 preprints sharpened it. Rozanova and Temerev showed that doubtful spaces behave like the inside of a word and are physically narrower. Schwartz showed that no published generator reproduces the dependence. Caniatti and Claude reported in October 2026 that it stops at the line break and at a drawing, and that labels almost never carry `qo`. Their repository is private and their paper states that, without page images, they could not tell whether the drawing effect was real or a transcription artefact.

This folder is an independent, public replication of those boundary results on the two checksum-verified editions kept here. It adds two measurements that use positions on the page images, and a prediction test on unseen quires. [Sources](../research/knowledge-base/05-word-boundaries-and-models.md)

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

The dependence is already gone at ordinary spaces two characters wide, with no drawing involved. A drawing ends the dependence because it puts distance between the words. The same decline appears in each Currier language and when the Zandbergen–Landini edition is aligned instead. [Table](junction-by-distance.csv) · [Coverage](distance-coverage.csv)

The measured width of a space depends on the shapes beside it, because a plume or a tall stem moves the edge of a rectangle. A second test removes that. An additive model gives every ending and every opening its own shift in pixels. What remains for each pair of signs is compared with how much more often than chance the pair occurs. Across 75 pair types the correlation is −0.61 (1,000 shuffles, p = 0.001). Each doubling of a pair's frequency over chance goes with about half a pixel less space. Favoured pairs such as `y` then `k` are written tighter than their shapes predict. Avoided pairs such as `r` then `q` or `y` then `a` are written wider. [Summary](pair-gap-summary.csv) · [Every pair](pair-gaps.csv)

## 2. The text was fitted to the layout

A text that exists before it is written out cannot know where the lines will break or where a plant will intrude. Its statistics at those places must match its statistics elsewhere. A displacement test checks this for the manuscript. Each page keeps its words in order, and its sequence of boundaries is slid along them by a random offset, so each drawing gap and line break lands on a different pair of neighbours.

| Boundary | Real layout | 400 displaced layouts | Displaced at or below real |
|---|---|---|---|
| Drawing gap | 0.14 bits | 0.30 (0.25 to 0.36) | 0 |
| Line break | 0.04 | 0.22 (0.20 to 0.25) | 0 |
| Paragraph break | 0.17 | 0.39 (0.31 to 0.46) | 0 |

These are uncorrected values, which a small sample inflates equally in every arrangement. The real drawing gaps and line breaks fall where neighbouring words are unrelated, and no displaced layout comes close. The word sequence depends on the layout. Whoever chose the word forms did so while placing them on this page, or on a draft with the same lines and drawings. [Table](layout-displacement.csv) · [Same-line comparison](junction-gap-matched.csv)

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

9,436 words on 202 pages, Zandbergen–Landini. The Takahashi edition gives 0.100 as well. The gain is positive in 14 of 15 held-out quires, with an interval clear of zero in nine, and in each of hands 1, 2, 3 and 5 (0.08 to 0.12 bits). Dropping words whose left neighbour is the same or a one-edit spelling leaves it at 0.106, so repetition does not produce it. [Pooled](q-held-out.csv) · [By quire](q-held-out-by-quire.csv) · [By hand](q-held-out-by-hand.csv) · [Fitted effects](q-context-effects.csv)

The same model scores labels. Treated as words after a drawing, 250 eligible labels should include 33 with `q`. Treated as line starts they should include 142. Six do. Labels are the extreme case of a word with nothing beside it. [Label scores](q-labels.csv)

Layout explains about a tenth of the choice. Most of the uncertainty about `q` remains, so the sign is conditioned by its surroundings without being determined by them.

## 5. The earlier ending result is the same effect

The ending study found that `-dy`, `-ey` and `-ol` help predict the following word. Inside a line those three endings share 0.023 bits with the next word (p = 0.002). Across a line break they share −0.001 bits (p = 0.52). A grammatical link between neighbouring words would cross the line break. This one does not, so it is better read as the left-hand side of the same junction. [Table](ending-reach.csv)

## 6. The earlier label lookups stay null

The corpus study looked up each plant-fragment label verbatim in the paragraphs of its own panel: 13 of 164 were found, against 12 expected when paragraph vocabularies are shuffled among the panels of a leaf. Labels drop the initial `q` that the same spelling often carries in running text, so a verbatim lookup could miss real matches. With an initial `q` ignored on both sides, 16 are found against 15.25 expected (p = 0.42). The Takahashi edition gives 14 against 13.25. The null does not come from the missing `q`. [Table](labels-without-q.csv)

## What this supports

- The initial `q`, and the pairings of endings and openings generally, were decided while writing, with the nearest ink in view. A reading that gives `q` a fixed plaintext value has to explain why that value appears after a neighbouring `y`, at the start of a line, and almost never beside a drawing or on a label.
- A fixed text copied out with arbitrary line breaks is ruled out for these features, in any language and under any cipher that ignores the page.
- Three accounts remain. The text may be meaningless and generated in place. It may carry a message in an encoding with free choices that the scribe settled by habit. It may have been composed for this layout line by line. These tests cannot separate them.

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

`ivtff.py` reads the two editions and keeps separators, line positions, paragraph marks and page variables. `common.py` holds the shuffle and resampling routines. NumPy is the only dependency. Seeds are fixed. Word rectangles are in [inputs/geometry](../inputs/geometry), with their licence and provenance.
