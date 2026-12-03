# Interword space measured directly on six odd-quire folios

Two visual readers located gaps on complete, unidentified writing lines from six pages of Beinecke MS 408. **54 of 101 ordinary, legible IT junctions** could be linked to the same physical position and measured. The median visible gap was **14 native pixels**, or **0.529 of the local distance between writing rows**. Individual retained widths ranged from 6 to 27 native pixels (0.282–1.159 local line pitches). The model evaluation can use these widths as held-out observations. The measurement itself assigns no meaning to a word or glyph. [All 103 registered slots, including exclusions](widths.csv) · [Coverage and sensitivity](coverage.csv)

| Folio | IT loci | Section and attributed hand | Available ordinary junctions | Accepted |
|---|---|---|---:|---:|
| f1r | 1, 2 | Text, hand 1 | 19 | 3 |
| f33r | 1, 2 | Herbal, hand 2 | 17 | 15 |
| f75r | 1, 2 | Biological, hand 2 | 12 | 5 |
| f88r | 7, 8 | Pharmaceutical, hand 1 | 17 | 7 |
| f94r | 1, 2 | Herbal, hand 3 | 18 | 17 |
| f99r | 15, 16 | Pharmaceutical, hand 1 | 18 | 7 |

The design selected the first two paragraph lines on each of six rectos using corpus metadata before inspecting their scans. The marked drawing interruptions on f75r account for two additional IT slots in the inventory. All six faces are fresh relative to the earlier quire-20 image pilot and belong to odd quires held out of generator training. The four validation faces contributed 46 accepted positions out of 70. The two format-development faces contributed eight of 31. They cover three attributed hands and four layout classes collectively. These results describe the first two paragraph lines on the selected faces, a sample that includes many paragraph openings. [Dated design](../../../research/protocols/ink-width.md) · [Selection and joins](slots.csv)

## How each junction was located

The first reader located the first three paragraph writing rows directly on each complete scan and marked points along their letter bodies. The three traces give a local row pitch at every x. The first and second lines were each straightened into a full-line strip with a 0–1000 horizontal ruler. A local contrast stretch made faint strokes more visible for inspection. No word boxes entered registration, measurement or scoring. All six original embedded bitmaps are 1,536 pixels high. Width is measured in the unstretched native image. The denominator is the vertical distance to the following writing line at the same x. This permits comparisons of writing scale but does not establish distances in millimetres. [Scan landmarks](landmarks.csv) · [Scan register and source identifiers](../../../inputs/facsimile/scan-register.csv)

Two AI visual readings used the same strips with different, independently sealed records. There was no suggested x-coordinate, glyph label, model output or word count on the strips. Each reader recorded all apparent word divisions from left to right, including uncertainties and intervening drawings. The first reader had previously seen counts and complete pages while setting up the experiment and might have recognized a page. The second reader did not see expected counts, the page key, word boxes or the first reading. Both could see glyph shapes. Their readings test identification of boundaries on the same registered row. They do not independently verify the page-to-row landmarks. [First reading](reader-one.csv) · [Second reading](second-blind-ratings.csv) · [Second reader’s notes](second-blind-notes.md)

For a junction to qualify, at least one reader's count had to equal the IT line count; the other count could differ by at most one. The readers had to identify mutually closest centers within a tolerance of 0.4 local row pitches (minimum five strip-ruler units). Their ordinals had to agree from a common margin. If both counts equalled the IT count, their left ordinals had to agree. Either reader could reject a candidate as ambiguous or interrupted by art. This permits a matched suffix after a single disagreement near the start of a line. It rules out forcing mismatched sequences into the transcript. [Frozen matching and pixel criteria](quantification.md)

Of 103 registered slots, 27 fell on three lines where neither reader's count matched IT. On f75r.1, their counts differed by two, ruling out six ordinary gaps on that line. Five more positions had an uncertainty or an illustration noted by a reader, four failed the center/ordinal checks, and two were drawing gaps in IT. The remaining 59 produced bounded pixel intervals. The first reader then checked the markers in enlarged crops with all model outcomes still hidden. Five flanks fell in faint parchment or touched an unrelated stroke; the final 54 span eight of twelve lines. Both complete IT lines were retained in the source inventory even on low-yield pages. This selection favours separations that are visually discernible; it cannot measure the distribution of all spaces on the six pages. [Final visual exclusions](review-exclusions.csv) · [Every pixel candidate](pixels.csv)

## Physical definition and checks

At each pair of independently nominated centers, the algorithm searches a narrow band around the writing body. It estimates the local parchment brightness, thresholds the ink and finds a fully bounded run of empty native columns. Width counts these blank columns. A missing valley cannot establish zero spacing or touching strokes. Every accepted width is positive. Ascenders or descenders outside the measured band may overlap horizontally.

For the 54 retained positions, the median absolute difference between the readers' midpoints was 0.039 row pitches. The second reader's independently estimated width differed from the raster by a median absolute 0.071 row pitches. At a looser ink threshold, 53 of 54 intervals still overlapped their primary interval and the median was 0.494 pitches. At a stricter threshold all 54 overlapped and the median was 0.557 pitches. The medians show how assigning pale edge pixels to pen or parchment affects a physical width. These comparisons are conditional on passing the agreement and visual gates. [Numerical summaries](coverage.csv)

![Four complete writing lines with their final flanking-ink checks and word ordinals](line-audit.png)

The first row, f1r.2, has no markers because the two independent visual word counts disagreed with IT. The other rows show accepted ink flanks in green. A red pair on f33r.2 marks the stroke rejected for entering from another line. The f75r.2 strip preserves the gap occupied by a drawing. The fully agreed f94r.2 line provides a comparison. Blue numerals identify the zero-based IT index of the word to the right. The full set of anonymous originals and annotated strips can be rebuilt offline.

## Reproduce

From the checkout root, replay the frozen visual and pixel decisions using Python's standard library. The output field `accepted` is 1 or 0, and `gap_line_heights` is populated only for accepted rows. Join the generator on `folio`, numeric IT `locus`, and the zero-based `right_index` within that locus.

```sh
python text-analysis/boundaries/ink-width/score.py --output /tmp/voy-width-score
diff -u text-analysis/boundaries/ink-width/widths.csv /tmp/voy-width-score/widths.csv
diff -u text-analysis/boundaries/ink-width/coverage.csv /tmp/voy-width-score/coverage.csv
```

To reconstruct the raster calculation and anonymous inspection strips from the tracked scan, use Python 3.12 with NumPy, SciPy, Pillow and PyMuPDF. The checked environment used versions 2.3.5, 1.17.0, 13.0.0 and 1.26.6, respectively. Input checks verify the PDF and IT transcript by SHA-256. Plain unmarked strips can be regenerated by omitting `--measure`. Human-readable IT spelling and generated words are absent from the released widths.

```sh
python text-analysis/boundaries/ink-width/measure.py --measure --output /tmp/voy-width-raster --sheets /tmp/voy-width-images
diff -u text-analysis/boundaries/ink-width/pixels.csv /tmp/voy-width-raster/pixels.csv
diff -u text-analysis/boundaries/ink-width/slots.csv /tmp/voy-width-raster/slots.csv
python text-analysis/boundaries/ink-width/score.py --input /tmp/voy-width-raster --output /tmp/voy-width-raster
```
