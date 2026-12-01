# Second masked visual reading

The second AI reader received twelve complete line strips under opaque IDs on 1 December 2026. Red ticks identified the writing row, and the scale ran from 0 to 1000 across its width. The reader inspected these supplied images and grayscale enlargements of their left and right halves. The enlargement retained the original horizontal positions and added an evenly graduated ruler. No word count, transcription, expected coordinates, broad/narrow assignments, or first-reader decisions were supplied. Each ordinal in the CSV counts candidate interword spaces from the left and includes flagged candidates. The physical edges and inferred segmentation are judgments by a model examining images.

The file `second-blind-ratings.csv` records 100 candidates. A zero flag denotes a reasonably clear visual interval. Ten candidates have individual uncertainty explanations, and three further intervals labelled `drawing` bridge an illustration between word groups. Ink-flank estimates for those three describe the span between the words and include intervening drawing strokes. The centre is the midpoint of the estimated flanks, rounded to the nearest ruler unit with halves rounded up. The source resolution and the visual estimates limit precision even where the position is recorded to a single unit.

- B6DCD6 is exceptionally pale. An isolated mark near the left edge supplied no clear preceding word. At the far right, a separate dark mark may be clipped or unrelated to the line. The reader flagged the corresponding candidate explicitly.
- D120B4 has a large central illustration. Apparent separations around ruler positions 85 and 757 have adjoining strokes, so the reader retained each span as one group. A different grouping could alter downstream ordinals.
- A9E778 and 6D7545 also contain illustrations between word groups. The reader kept each physical interruption in the raw ordinal sequence.
- Nearby lines enter several strips. Where distinguishable, their ink was ignored when judging the line flanked by the red ticks.

The raw observation file was frozen and copied into the repository before comparison with other ratings or field coordinates. Its SHA-256 digest is `792e8be78ca2d5364bf6953c43d6d7a1d1b8d0b5692d22883c3b480188048852`.

## Comparison after both readings were frozen

The join in [widths.csv](widths.csv) links the two nominations to manuscript loci and records exclusions. Of 103 prespecified positions, 59 passed the initial checks for text, ordinal consistency, ambiguity, and location. Five further positions failed pixel-flank inspection. The 54 accepted positions cover eight of twelve lines on six folio faces. Among these 54, the median absolute horizontal difference between the two visual centres was 0.0385 times the local line pitch. The median absolute difference between the second reader's visual ink-flank width and the accepted raster width was 0.0707 times the pitch. Both agreement figures apply to the selected, mutually locatable spaces. Across the full roster, 27 candidate positions belong to lines where both visual word counts differed from the transcription.
