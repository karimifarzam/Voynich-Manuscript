# Can an ending and opening together predict the size of a space?

On 1,705 held-out Takahashi lines, predicting a relative gap from the particular ending–opening combination reduced error from **4.79 to 4.74 rectangle pixels**. The improvement was small and varied across the nine physical quires. The second transcription showed a similar change. Neither quire-level interval establishes a consistent advantage on new quires. [All estimates and quire intervals](shape-effects.csv)

| Odd-quire evaluation | Lines | Error with separate signs, px | Error with pair, px | Reduction in mean squared error, px² (95% quire bootstrap) | Quires improved |
|---|---:|---:|---:|---:|---:|
| Takahashi (IT) | 1,705 | 4.793 | 4.737 | +0.537 (−0.150 to +0.927) | 7/9 |
| Zandbergen–Landini (ZL) | 1,430 | 4.559 | 4.510 | +0.448 (−0.043 to +0.681) | 7/9 |

## Two gaps on the same line

Half the physical quires supplied training text. Each comparison in the remaining quires uses two junctions on the same writing line. They share one exact edge sign, differ on their other edge and share no word. A fixed hash chooses the pair without using its spacing. Equal gaps remain in the test. The example below is the first eligible Takahashi line on f1r, selected before seeing results. In this case the simpler model was more accurate. [Every comparison, including words and token indices](shape-loci.csv)

![The first line of f1r. Both shory and sholdy begin with sh. The first junction has a 9-pixel rectangle gap, the second 6 pixels. The separate-sign model predicts the difference almost exactly.](f1r-example.png)

The baseline estimated additive contributions for the left ending, right opening, position on the line, word lengths and dimensions of the two editorial rectangles. Subtracting each even-quire line's mean in training removes its common spacing level. An extra term estimated how the particular combination departed from this baseline. Its fit uses 90 combinations in IT and 79 in ZL; each appeared at least ten times in the training lines. Both predictions for an odd-quire line compare its later junction with its earlier one. Neither prediction saw the two observed widths. [Design, controls and selection rules](../../../research/protocols/shape-transfer.md) · [Training and test coverage](shape-support.csv)

Quire 13 contributed 730 IT and 656 ZL lines, and gained 1.105 and 0.764 px² respectively. Averaging the eight other quires' lines gives a gain of 0.111 and 0.180 px². Quires 1 and 19 lost accuracy in both editions. Whole-quire two-sided sign-exchange probabilities for the primary estimate were 0.285 and 0.164. The editions overlap in both manuscript and rectangle inventory. [Each quire and matching stratum](shape-effects.csv)

## How much could the test detect?

In all 199 controls per edition we shuffled the unexplained training gaps within their writing line, learned the resulting correction, and predicted the unchanged held-out comparisons. In IT the shuffled gains averaged −0.058 px² (central 95% −0.249 to +0.115); in ZL −0.050 (−0.226 to +0.119). Both historical-data gains exceeded every such shuffle. This comparison measures whether the particular training residuals helped on the historical test set. The quire bootstrap above asks how much the answer depends on which quires contributed; the two references answer different questions. [Shuffle results](shape-placebo.csv)

One simulated additive-only manuscript per edition yielded −0.029 and −0.068 px². Adding a fixed +3 or −3 px offset for each known combination to the same synthetic noise gave gains of +12.384 and +12.866 px², recovering the planted pattern in all nine quires in both editions. The historical effect is much smaller. [Synthetic checks](shape-effects.csv)

EVA identifies conventional sign classes. The rectangles cover whole words on a three-pixel grid and may absorb optical or transcription effects. Positions on one line share a local setting, but individual stroke contours, local pitch and overlap still vary. This experiment cannot determine what the words mean or whether the manuscript's writer intentionally marked these combinations. [Word-rectangle source and units](../../../inputs/geometry/NOTICE.md)

## Reproduction

From the repository root run the two commands below. The model uses the repository's Python and NumPy dependencies. Rendering the optional guide uses the publication dependencies and DejaVu Sans fonts.

```sh
python text-analysis/boundaries/shape-transfer/compare.py --inputs transcriptions --output build/shape-transfer
python text-analysis/boundaries/shape-transfer/illustrate.py --tables build/shape-transfer --output build/shape-transfer/f1r-example.png
```
