# Disputed spaces between the same two glyphs

Where the two editions disagree about a word division, the space is narrower than an agreed space between **the same two glyphs on the same page**. Across 772 measurable disputes on 144 pages, the editorial rectangles put a dispute **4.74 grid pixels** closer than the mean of its exact-pair controls (95% page-bootstrap interval 4.44–5.03). 92.2% of disputes are narrower than their controls. Comparing all same-page agreed spaces regardless of glyphs gives 5.76 pixels. **82.4%** of that shape-blind contrast survives exact matching (78.7–85.9%), so the flanking shapes explain under a fifth of it. [Design, fixed before any width was read](../../../research/protocols/matched-pairs.md) · [Every measured set](rectangle-sets.csv) · [Summary table](rectangle-test.csv)

This answers the shape confound left open by the [six-line stroke study](../stroke-endpoints/README.md#what-the-contrast-supports): none of its twelve disputed cuts had an agreed space with the same two flanking units on its line. It holds in each half of a fixed leaf split and in each of the three main hands.

| Scope | Disputes | Pages | Dispute minus exact-pair controls, grid px | Narrower than controls | Contrast surviving exact match |
|---|---:|---:|---:|---:|---:|
| All measurable | 772 | 144 | −4.74 (−5.03 to −4.44) | 92.2% | 82.4% (78.7–85.9) |
| IT space, ZL doubtful | 597 | 128 | −4.56 (−4.89 to −4.23) | 91.1% | 82.3% |
| IT space, ZL joined | 175 | 80 | −5.38 (−5.78 to −4.96) | 96.0% | 82.5% |
| Pilot leaves | 368 | 72 | −4.73 (−5.09 to −4.38) | 92.4% | 80.2% |
| Validation leaves | 404 | 72 | −4.75 (−5.19 to −4.31) | 92.1% | 84.4% |
| Hand 1 | 179 | 74 | −5.29 | 92.7% | 95.1% |
| Hand 2 | 279 | 36 | −4.56 | 89.2% | 76.6% |
| Hand 3 | 306 | 31 | −4.55 | 94.4% | 80.3% |

The rectangles sit on a 3-pixel grid in a layout about 600 pixels wide, and 76.3% of the measured disputes have touching or overlapping rectangles. The commonest matched pair is `r|a`, with 84 disputes: their median rectangle gap is 0 against a 3-pixel median for same-page `r|a` controls.

## Before any width: how many disputes have a matched control?

The two editions share an identical de-spaced glyph string on 2,364 paragraph lines. These hold 14,734 agreed spaces and 1,623 disputed cuts on 98 leaves. A control with the same flanking units exists on the same line for only **250** disputes (15.4%), and in the same third of that line for **96**. On the same page the count rises to **1,046** (64.4%); within the same hand and section, to 1,521. Hands 4 and 5 contribute 32 disputes and only ten same-page matches. A blind ink study that insists on same-line, exact-pair controls must therefore sample many more lines than the six-line pilot. [Coverage by tier, dispute type and hand](coverage.csv) · [Every dispute and its control counts](disputes.csv)

| Dispute type | Disputes | Same line | Same page | Same hand and section | Anywhere |
|---|---:|---:|---:|---:|---:|
| IT space, ZL doubtful | 859 | 147 | 599 | 823 | 847 |
| IT joined, ZL doubtful | 454 | 55 | 239 | 409 | 436 |
| IT space, ZL joined | 247 | 43 | 176 | 235 | 245 |
| IT joined, ZL space | 63 | 5 | 32 | 54 | 62 |

The [measurement queue](queue.csv) pairs each of the 1,046 page-matched disputes with one control: the nearest line, then the nearest relative position, with ties broken by a hash. It assigns whole leaves to a pilot half (496 sets) or a validation half (550). It was committed before any width was computed and can be handed to blind readers as it stands.

## The same contrast on the ink of one glyph pair

Koen Gheuens measured the ink between `r` and `a` in 47 clips for his reader survey. Holding that pair fixed, agreed spaces have a median of **19.82** scan pixels (17 clips), disputes **16.15** (20) and agreed joins **6.92** (10). The ranges overlap: disputes run from 5.74 to 21.29 and agreed spaces from 11.65 to 44.89. The author chose the clips across ZL classes, so the medians describe this sample only. [Ink check](ink-check.csv) · [Source crosswalk](../reader-spaces/crosswalk.csv)

## Limits

- Rectangles are a third editorial reading, not ink. They follow an IT-based transcription, so the 517 disputes that IT writes as one word have no rectangle gap. These are probably the closest cases, and leaving them out makes the rectangle test conservative.
- An editor who sees a narrow space may write a doubtful separator *because* it is narrow. The result shows that disputes are physically closer than agreed spaces with the same shapes. It does not show where the scribe meant a word to end.
- Controls are page-level means; some disputes share controls, and the bootstrap resamples whole pages to respect that.

## Reproduce

Standard library only, from the repository root. The census needs the two transcriptions; the width stage also reads `inputs/geometry/word-boxes.csv` and the reader-space crosswalk.

```sh
python text-analysis/boundaries/matched-pairs/census.py --output /tmp/voy-matched
python text-analysis/boundaries/matched-pairs/widths.py --output /tmp/voy-matched
diff -u text-analysis/boundaries/matched-pairs/rectangle-test.csv /tmp/voy-matched/rectangle-test.csv
```
