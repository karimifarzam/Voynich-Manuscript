# Do words resemble the word directly above them?

A word directly above another has no detectable advantage over its two flanking neighbours on that same preceding line. In Takahashi, the primary comparison finds 21 near-matches in 358 aligned pairs (5.87%) and 40 in 716 flanking pairs (5.59%). The difference is +0.28 percentage points. A gathering-level 95% bootstrap interval runs from −2.10 to +2.58 points. The aligned and comparison source words all have the same EVA-unit length. The much larger sample without that length requirement yields +0.01 points. [Results](vertical-summary.csv) · [Protocol frozen before computation](../../research/protocols/vertical.md)

| Comparison | IT targets | IT aligned minus control, percentage points (95% quire interval) | ZL targets | ZL aligned minus control, percentage points (95% quire interval) |
|---|---:|---:|---:|---:|
| Equal-length flanks, primary | 358 | +0.28 (−2.10 to +2.58) | 237 | +0.21 (−2.43 to +3.33) |
| Flanks of any length | 8,797 | +0.01 (−0.72 to +0.93) | 5,917 | +0.15 (−0.87 to +1.32) |
| Within the same line pair, exact reading-order lag and both lengths | 162 | +0.62 (−6.67 to +4.13) | 106 | −0.94 (−7.15 to +2.50) |

A near-match means identical or one insertion, deletion or substitution in EVA units, counting each common bench group as one. The exact-spelling result for the primary comparison is 1.12% versus 1.26% in IT and 0.84% versus 1.27% in ZL. The exact-lag check contains no identical spellings in either arm of either edition. Its zero bootstrap spread for exact identity reflects those sparse observations.

## Geometry and reading order

For each word inside a line, find the closest mapped word horizontally on the preceding line of the same paragraph and hand. Require its centre to lie within half the narrower word's width. Its immediate left and right neighbours must bracket the lower word, lie outside that narrow alignment band, and pass the same vertical-height check. The three upper words must all be inside their line. Lines broken by a drawing and transitions across paragraph boundaries are excluded. Each lower target supplies three observations against exactly the same two lines. For source-to-target reading-order lag *d*, the two flank lags are *d*−1 and *d*+1, so their mean equals *d*. Restricting source length prevents the comparison benefiting simply because edit distance depends on word length.

The control still permits a nonlinear relation between spelling and reading-order lag. A second comparison holds lag exactly constant and holds both unit lengths and upper/lower position categories constant inside the same actual line pair. It changes both word identities to find a pair whose centres lie more than the mean of their widths apart. Most rows have no off-axis comparison meeting all these conditions. The small surviving sample has little power to distinguish a modest vertical preference.

## Coverage and uncertainty

Across the 223 panels with rectangles, the shared exact-run aligner registers 36,792/37,495 IT tokens (98.1%) and 32,049/38,042 ZL tokens (84.2%), including all locus types. The geometry file was based on a Takahashi-derived transcription. Both editions use the same boxes and shared sequences can align more readily. After excluding unsuitable transitions, 2,584 IT and 2,595 ZL pairs of adjacent lines are eligible before word-level requirements. Every geometry-bearing panel, including those contributing no tests, has a coverage row. Coordinates are semi-automatically attached word rectangles on a three-pixel grid, not traced ink or independent observations of how the writer worked. [Coverage by panel](vertical-coverage.csv) · [Rectangle provenance and licence](../../inputs/geometry/NOTICE.md)

For the IT primary comparison, 17 panels have a positive difference, 23 negative and 59 tied. Six quires are positive, five negative and four tied. Quire T supplies 153 of the 358 targets and M supplies 86. Omitting one quire at a time gives −0.14 to +0.72 points. The analogous ZL range is −0.44 to +0.56. The primary 95% interval resamples whole quires with replacement. A supplementary sensitivity interval resamples whole panels and gives −2.47 to +2.98 points for IT, −3.26 to +3.91 for ZL. The estimates weight each eligible target equally, allowing a large quire to contribute more. Neither resampling procedure corrects transcription or box-placement error. [Panel counts and differences](vertical-panels.csv) · [Quire counts and differences](vertical-quires.csv)

## What the measurement can establish

The published preprint asks whether a word or a near-relative occurs *anywhere* in the preceding line. A copy drawn from anywhere on that line, with no preference for the x-coordinate, can satisfy that broader prediction and give a null result here. Interior words were selected deliberately, so the result also leaves claims about initial columns or marginal signs open. The data give no direct observation of a writer copying, reading a source, composing or generating a string. An association could also arise from repeated topics, spelling conventions, line width or registration. [Caniatti and Claude, October 2026 preprint](https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf)

## Replay

From the repository root, run the command below. The script verifies the rectangle and transcription inputs through the existing loaders. Only NumPy and the Python standard library are needed beyond the supplied files.

```sh
python text-analysis/boundaries/vertical.py --output build/vertical
```

The four CSVs are named `vertical-summary.csv`, `vertical-panels.csv`, `vertical-quires.csv` and `vertical-coverage.csv`. The bootstrap uses 5,000 draws and reports percentage points. The mean of the two flanking scores can yield a half hit. For the exact-lag check, each matched stratum's control rate is weighted by its number of aligned pairs.
