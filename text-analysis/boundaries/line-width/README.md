# The tightest and widest spaces on the same line

For each eligible odd-quire paragraph line, we selected two gaps that share no word and differ as much as possible in the word-box inventory. Scores for letter pairs had already been learned on even quires, using their ordinary junctions without reference to width. A high score means that an ending and opening occurred more often together than their separate frequencies would predict. A positive tight-minus-wide difference means that learned combinations tend to occupy the tighter position. This quantity differs from the mutual information calculated anew within each width bin in the generator study. [Fixed design](../../../research/protocols/line-width.md) · [Implementation](compare.py)

| Odd-quire edition and selection | Matched lines | Mean tight-minus-wide pair score, bits (95% quire bootstrap) | Tight y→q | Wide y→q |
|---|---:|---:|---:|---:|
| Takahashi, whole line | 1,892 | +0.193 (0.110 to 0.243) | 7.40% | 10.62% |
| Zandbergen–Landini, whole line | 1,650 | +0.174 (0.059 to 0.236) | 12.36% | 11.27% |
| Takahashi, within the same half and away from the ends | 1,047 | +0.226 (0.154 to 0.266) | 12.13% | 13.37% |
| Zandbergen–Landini, same restriction | 825 | +0.193 (0.099 to 0.227) | 16.00% | 14.30% |

Nine odd quires supplied eligible lines. The primary score rose at the tight position in all nine Takahashi quires and eight of nine Zandbergen–Landini quires. Exchanging the labels for an entire quire gives two-sided probabilities 0.0039 and 0.0156. In the restricted comparison the score rose in all nine quires in both editions. The training score and all comparisons use the same manuscript and word inventory. [By quire and edition](line-width-effects.csv) · [Intervals and sign tests](line-width-uncertainty.csv)

**One specific pair tells a different story.** In Takahashi there were 127 lines where only the tighter junction was y→q and 188 where only the wider one was. Both y endings and q openings were individually less common at the selected tight positions. After accounting for those marginal counts with an odds ratio, the y-to-q association was stronger at the tight position (tight/wide odds ratio 1.50). The corresponding Zandbergen–Landini odds ratio was 1.61 although its raw frequency difference had the opposite sign. “More tightly associated” and “more frequent at the tight position” are different predictions. Modern punctuation, sounds and word meanings cannot be identified by these measurements.

The input gaps come from consecutive editorial rectangles on clear, clean junctions spanning −6 to 30 grid pixels. In the main IT comparison the tight gaps averaged 1.07 and the wide ones 10.58, so many “wide” selections fall below the generator's absolute 12-pixel cutoff. A fixed hash chooses between equal-width alternatives. The sensitivity comparison reselects the pair after excluding the outside junctions and requiring both gaps to be on the same side of the midpoint. The table of individual lines gives exact spelling, width, score, and zero-based index of the right word for each selected junction. [Every named pair](line-pairs.csv)

Run `python text-analysis/boundaries/line-width/compare.py --output build/line-width` from the checkout root.

An independent reconstruction repeats all selected rows and sign tests and checks the selection on a synthetic reversed-width line. A post hoc comparison keeping each panel’s tight- and wide-position marginal frequencies, but combining its endings and openings independently, predicts a negative tight-minus-wide score in both editions (IT −0.074, ZL −0.044). The observed mean score difference is positive. [Validation code](validate.py)
