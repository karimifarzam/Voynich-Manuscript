# Direct interword ink gaps on six text pages

In this pilot the two strokes on either side of a favoured EVA `y → q` junction had a median of **13.5 blank columns** between them. The avoided group and neutral group each had a median of **16**. These counts use the scale of a scan 1,536 pixels high. Of 111 candidates, 72 had a visually credible gap in the measured writing band. The difference is descriptive. Class, stroke shape, distinguishability and retention are confounded, and the study covers six faces of three consecutive leaves in quire 20.

| Group | Selected | Visually retained | Median at 1,536-pixel page height | Median on the two faces passing both ordinal checks |
|---|---:|---:|---:|---:|
| Favoured, y → q | 37 | 26 | 13.5 | 13 (7 of 7) |
| Avoided, r → q or y → a | 37 | 24 | 16 | 15 (5 of 7) |
| Neutral pair types | 37 | 22 | 16 | 15.5 (4 of 7) |

Across the five faces where both favoured and avoided gaps survived review, the favoured median was smaller on each. On f105r, just one of 21 candidates survived. At ink thresholds 16, 24 and 32, the favoured medians were 13, 13.5 and 13.5. Avoided medians were 15, 16 and 16.5. Neutral medians were 15.5, 16 and 16. All 72 retained intervals overlapped the primary interval at each threshold. Of the avoided items, 17 retained junctions were r → q and seven were y → a. Twelve of the 22 retained neutral junctions were y → o. The pilot cannot isolate an effect of pair preference beyond those letter shapes.

## What was measured

The pinned [design](../../../research/protocols/ink.md) precedes the class comparison. Starting at f103r, the pilot takes six consecutive faces, f103r/v, f104r/v and f105r/v. IT paragraph types P0 and P1 supply clean, ordinary-space neighbours with consecutive matching word inventory records. The two avoided types occur only 327 times among *all* eligible items across the manuscript (235 r → q and 92 y → a). An exactly balanced three-way study using them could contain at most 981 items. Separate local balance can reduce that ceiling further. The sample uses hash order within each page and class, capped at the size of the smallest class on that page. [Eligible counts](eligible.csv)

Four points per face were identified by inspecting the raster at the first and last transcribed paragraph lines, marking the horizontal endpoints of the first and last words and the approximate vertical writing body. No measured gap, class or word spelling was displayed to place these landmarks. A least-squares affine transform maps the corresponding inventory landmarks to native scan coordinates. The estimated midpoint of two box edges only locates a small search window. The gap measurement uses raster intensity. **Registration still depends on the boxes for the estimated word ordinal and starting position.** It is independent of their recorded numeric spacing only in the measurement of the final endpoints. [Calibration landmarks](registration.csv)

Rasterization was avoided by extracting the page's embedded RGB bitmap from the repository PDF. Native images are 1,536 pixels high except f104r at 768. A local 80th-percentile grayscale background, intensity threshold and connected-pixel filter identify candidate ink. The program projects a short horizontal writing-body band across 3 or 5 native rows. It chooses the nearest fully bounded clear interval within 5 equivalent pixels of the nominated center, and it leaves a missing interval blank. Each retained measurement counts blank columns between the flanking ink pixels, so a width of 1 means one apparently empty column. This measures separation in a local band. A flourish above or below it can cross the same horizontal coordinates. The two page scales and the native widths are recorded for every item. Pooling unscaled native widths would give 11, 10 and 10 pixels for favoured, avoided and neutral. Page-height normalization is a resolution adjustment, not a millimetre calibration. [Measurements](measurements.csv)

## Blind visual inspection and ordinal checks

A single AI visual reviewer inspected the 111 anonymized crops in hash-shuffled order. It saw the raster, the proposed center and band, and the detected left and right flanks, with page, transcription, edge class, numerical gap and inventory width hidden. Glyph shapes were visible and could sometimes cue the class. A crop passed only when both marks appeared to bound different word groups in the writing body. Decisions were recorded before joining the class table. There were 39 exclusions, including marks in one visual word, interference by ink from another line, mislocated writing bodies, and four unbounded cases. No apparent contact was adjudicated as a true zero. Thirteen editorial gaps were zero or negative. Eight had visible separation in the accepted image band, and five were unresolved. Four unbounded image readings were kept missing; none is evidence that two words touched. [Decisions](blind-review.csv)

![Eight anonymized manuscript crops illustrating accepted and excluded ink-gap measurements](review-examples.png)

The top row shows four accepted visible gaps (IDs 014, 038, 066, 097), each with an editorial gap of zero or less; 097 has just two native blank pixels. The bottom row shows a stain, a stroke from another line, an unbounded candidate, and a mislocated band (017, 028, 035, 048). Red ticks give the estimated horizontal center and body level. Green ticks flag estimated ink flanks. The examples were chosen for illustration after scoring.

To check indexing away from the calibration rows, two interior line strips per face were presented without the proposed junction. The same observer counted from the visible line start to the second/third word boundary, marked its approximate x and y, and recorded ambiguity before opening predicted coordinates. The strips were centered vertically by the fitted map, so this is a check of the assigned location, not completely independent line discovery. Of 12 checks, seven were clear enough to read, three had an ambiguous early separation, and on two the line onset was clipped. Six of the seven clear readings agreed to within nine pixels in both directions at the 1,536-high scale. The seventh, f103v.12, disagreed by 90 pixels horizontally and 21 vertically, consistent with confusion of a word or neighbouring row. The check cannot adjudicate which locator erred. F103r and f104v were the only faces with two clear readings and both absolute differences at most 12 equivalent pixels, a sensitivity criterion set before joining edge classes. Mere proximity to a blank in a crop therefore cannot guarantee its IT ordinal. The two-face subset is too small for inference. [Manual coordinates](heldout-landmarks.csv) · [Errors](registration-checks.csv) · [Per-face and pooled summaries](summary.csv)

## Reproduction

From the checkout root, replay the archived blinded decisions and measured pixels offline using Python's standard library.

```sh
python text-analysis/boundaries/ink/score.py --output /tmp/voy-ink-score
diff -u text-analysis/boundaries/ink/summary.csv /tmp/voy-ink-score/summary.csv
diff -u text-analysis/boundaries/ink/registration-checks.csv /tmp/voy-ink-score/registration-checks.csv
```

To independently reconstruct pixel widths, candidate sampling and visual inspection sheets from the tracked scan, run the following. The tested environment used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 and PyMuPDF 1.26.6. The full six-face pass took about 12 seconds. The program checks the SHA-256 digests of the scan, word inventory and IT input. The score replay preserves the archived visual annotations. A new reader can rerate the optional cropped sheets independently.

```sh
python text-analysis/boundaries/ink/rebuild.py --output /tmp/voy-ink-raster --sheets /tmp/voy-ink-plates
diff -u text-analysis/boundaries/ink/measurements.csv /tmp/voy-ink-raster/measurements.csv
diff -u text-analysis/boundaries/ink/eligible.csv /tmp/voy-ink-raster/eligible.csv
python text-analysis/boundaries/ink/score.py --input /tmp/voy-ink-raster --output /tmp/voy-ink-raster
```
