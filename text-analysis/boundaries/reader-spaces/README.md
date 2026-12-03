# Human measurements of the same two glyph shapes

At 31 matched sites on 20 leaves, wider editorial gaps generally correspond to wider ink gaps measured by Koen Gheuens. The tie-aware Spearman correlation was **0.616**, with a 95% interval of **0.284–0.843** after resampling whole leaves. But an individual box gap can seriously misrepresent a visible separation. In 17 cases the boxes *touched*. Their ink gaps spanned **11.15–20.72 scan pixels**. This is a test of one particular recurring glyph junction. [Crosswalk](crosswalk.csv) · [Correlations and intervals](rank-comparisons.csv) · [Measurements by group](ink-ranges.csv)

[Read the video images against the original folios and the votes](video-walkthrough.md) · [Plot of all 47 measured gaps](vote-widths.png)

## What came from the independent study

In October and November 2026, 1,697 people completed a usable run of Gheuens’s survey, choosing “one word” or “two words” for marked locations. Of 63 distinct clips, 47 showed the EVA pattern conventionally written or·aiin, with a glyph r on the left of the possible division and a on the right. Gheuens measured the distance from the last ink of the r to the first ink of the a. His source estimates that one gap-width threshold predicts 76.3% of decisions among participants who completed all 65 presentations, while participants repeat their own response 86.7% of the time on repeated clips across usable runs. These numbers describe decisions by modern readers. The creator posted the aggregate data on 28 November and discussed the findings on 29 November. [Primary data and methods](https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/results) · [Author’s discussion](https://www.voynich.ninja/thread-6354.html)

## The new comparison

We matched all 47 locations to both transcriptions by verifying the reported ZL position and the sequence of glyphs at the corresponding position in IT. There are two distinct sites on each of f101r.5 and f104v.38. The one noted spelling variant, ar·aiin in IT on f31v.5, keeps the r and a at the junction. Four items lacked aligned inventory boxes, including two joined IT items. Twelve more lay within one word box. The remaining 31 had two consecutive boxes. On those same 31 items, reader agreement with “two” had rank correlation 0.810 with ink width and 0.566 with box width. These coefficients share the same observations. Their difference is descriptive. Excluding the f31v.5 variant leaves a rank correlation of 0.578 on 30 sites. The 16 matched items on nine odd-quire leaves gave an ink–box correlation of 0.832. [Fixed design](../../../research/protocols/reader-spaces.md) · [Code](compare.py)

The two examples below both have editorial rectangles overlapping by 3 grid pixels. The readers saw a five-line crop with the target bracketed. The difference is about 12 scan pixels and 63 percentage points of readers. The original, unmarked JPEGs are linked below. The survey interface superimposed the brackets using the released coordinates.

| Locus | Gheuens’s ink measurement | Readers choosing “two” | Original clip |
|---|---:|---:|---|
| f31v.5 | 8.87 px | 31.75% | [c04](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c04.jpg) |
| f112v.18 | 21.29 px | 95.24% | [c45](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c45.jpg) |

Across the full 47, IT's 14 joined sites have a median human ink gap of 7.43 px and its 33 split sites a median of 17.73 px. Requiring two boxes thus preferentially removes smaller actual gaps. This sample was assembled around selected readings of the same two shapes. Its 31 measurable box gaps span only −3 to 9 on the inventory grid. It cannot independently retest the generator's 12–30 grid-pixel bin. The source scan pixels, the inventory grid and a fraction of a writing-line height refer to three different scales.

Run `python text-analysis/boundaries/reader-spaces/compare.py --output build/reader-spaces` from the repository root. The linked table credits Gheuens and preserves the source checksum. [Source and license](../../../inputs/reader-spaces/NOTICE.md)
