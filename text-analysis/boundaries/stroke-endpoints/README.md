# Measuring strokes when the word boundary is in dispute

Two AI readers measured the same 49 ink intervals on six leaves without having to call anything a word. The sample includes 12 disputed spaces, six positions that both transcriptions place *inside* a word, and 31 ordinary spaces that both mark. Nine more tiles had an uncertain or unlocatable reading. The inventory includes one drawing interruption that was never presented as an ink gap. [All sites and outcomes](endpoints.csv) · [Coverage](coverage.csv)

| Position in the IT and ZL editions | Registered | Measured by both readers | Median distance, local row pitches | At or below a quarter pitch |
|---|---:|---:|---:|---:|
| Both editions mark an ordinary space | 38 | 31 | 0.549 | 1 |
| Disputed separator | 14 | 12 | 0.259 | 5 |
| Both editions place the cut inside a word | 6 | 6 | 0.118 | 6 |
| Separated by a drawing | 1 | 0 | — | — |

Of the eight disputed sites that one edition actually joins, seven could be measured, including three at or below a quarter pitch. The other six disputes concern an ordinary space in one edition and a doubtful one in the other; five of those could be measured. All 49 accepted intervals showed positive separation in the prescribed writing-body band. No contact was endorsed by both readers. The new sampling method reaches close strokes omitted when complete word counts must agree. Its 12 close intervals include six predetermined inside-word controls, so they cannot all be counted as interword observations for a generator. [Sampling design](../../../research/protocols/stroke-endpoints.md)

![Six enlarged original-color crops labelled with folio, glyph cut and reader outcomes](examples.png)

Upper blue ticks show the first reader’s flanks; lower copper ticks show the second’s. A pitch is the local vertical distance from the target writing row to the next row. At f2v.1 the first two letters of the same word have discernible space between their strokes. The nearby o–d interval measures 0.196 pitches and is split by IT but joined by ZL. The agreed ordinary space four transcribed characters further on measures 0.478 pitches. At f57r.2 both readers could not confidently locate the intended stroke pair. The final two numbers in the first-row headings, 22 and 26, locate cuts in the same concatenated line. [Six complete marked writing lines](registered-lines.png) · [58 original, unmarked RGB crops](native-rasters.zip)

## What the contrast supports

Each of the twelve accepted disputed cuts was narrower than the accepted agreed space closest to it in character position on its own line. The median paired difference was −0.387 pitches. Ten distinct ordinary controls were used: two served more than once. The six selected lines share 12 informative comparisons, so these observations are dependent. None of these disputed cuts had an accepted ordinary space with exactly the same two flanking EVA units on the same line. Differences in the shapes of the signs can contribute to the result. Agreed spaces ranged from 0.235 to 1.050 pitches and disputed sites from 0.167 to 0.421, with overlap between them. Width alone cannot recover the two editorial classes exactly even in this sample. [Individual within-line controls](same-line-controls.csv)

The six lines were selected after consulting separator inventories to include disagreements across several attributed hands, before measuring the raster. All six leaves were new to the previous two local image pilots. One specific interval had already been measured by a separate investigator: the first r–a site on f58v.4 is c18 in Gheuens’s reader survey. His crop yielded 16.17 pixels and 67.5% of participants selected two words. Our estimate is 0.337 local row pitches on a different-resolution scan and a differently defined narrow writing-body band. Counting this item as two independent manuscript examples would duplicate the evidence. [Survey crosswalk](../reader-spaces/crosswalk.csv) · [Primary survey](https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/results)

## How to audit a location

The six exact loci are f2v.1, f21r.1, f57r.2, f58v.4, f79r.1 and f87r.1. They cover hands 1, 2, 3 and 5 and herbal, star-paragraph and biological layouts. The complete de-spaced EVA line is character-for-character identical in IT and ZL at each locus. From these lines the study includes every potential boundary in either edition. The additional control on each line is the first eligible cut after the first complete EVA unit of a word, as set in advance. This convenience sample of six internal cuts is heavily influenced by initial letter shapes.

A locator traced the common spelling on the complete native page and nominated the approximate x position of each target between specified signs. The locator saw both transcriptions; no word boxes or previously measured gap widths were used. Piecewise-linear landmarks specify the writing-body height and local pitch. The released unmarked color rasters are lossless crops of the embedded Archive/Yale PDF bitmaps, which are themselves photographic reproductions. The anonymous display adds local contrast, targeting ticks and a ruler. Reviewers shared one registration. Their endpoint agreement cannot establish independently that every named transcription cut was pinpointed correctly. [Manuscript cut inventory](sites.csv) · [Page landmarks](lines.csv) · [Native coordinates and thresholds](registration.csv)

Each reader traced both ink flanks on a 0–100 crop ruler without knowing the recorded editorial status. The locator also served as the first reader and might remember the shapes. The second reader received only shuffled, opaque-ID crops and the endpoint instructions. Both could decline to locate a target without making a word judgment. To accept an item the two readers needed to call it separate or touching together and to meet the prespecified tolerances for both flanks and their midpoint. The consensus width is their mean span converted to native pixels, minus one pixel for the two flanking ink centers. All nine unmeasured tiles lacked two definite decisions; no pair of definite readings failed the numerical tolerance. Individual endpoints are approximate, especially on faint writing. The plain raster, folio, crop rectangle and local scale remain available for re-rating or testing another observable. [Decision rules](decisions.md) · [First reader](reader-one.csv) · [Second reader](reader-two.csv)

A second calculation used grayscale ink contrast and counted the clear native columns in a narrow horizontal band near the nominated location. It yielded a bounded primary interval at 48 of the 49 visually measured sites, with median absolute difference 0.027 pitches. The two alternate thresholds yielded 48 intervals each, with median absolute differences of 0.065 and 0.027. This sensitivity test uses the same target location as the readers. An empty or occupied column can result from faint parchment or an overlapping stroke; the automatic calculation never overrides an unresolved pair of visual readings. [Raster and reader measurements](endpoints.csv)

## Reproduction and field definitions

From the checkout root, a standard-library replay verifies the complete six de-spaced IT/ZL lines, their candidate cuts and their token joins before rebuilding the three result tables. In `endpoints.csv`, `cut` is the number of characters to the left of the division in the common de-spaced EVA line. `it_left_index` and `it_right_index` are the zero-based IT token indices on the two sides; they coincide for a joined cut. A full stop denotes an ordinary space, a comma a doubtful separator and a hyphen an illustration interruption.

```sh
python text-analysis/boundaries/stroke-endpoints/score.py --output /tmp/voy-stroke-score
diff -u text-analysis/boundaries/stroke-endpoints/coverage.csv /tmp/voy-stroke-score/coverage.csv
diff -u text-analysis/boundaries/stroke-endpoints/endpoints.csv /tmp/voy-stroke-score/endpoints.csv
diff -u text-analysis/boundaries/stroke-endpoints/same-line-controls.csv /tmp/voy-stroke-score/same-line-controls.csv
```

Optional pixel replay requires NumPy, SciPy, Pillow and PyMuPDF. It extracts the actual embedded image, rescales the recorded survey landmarks to native coordinates, makes all 58 original and anonymous tiles, and reproduces the grayscale results and registered line image. The tested environment used Python 3.12, NumPy 2.3.5, SciPy 1.17.0, Pillow 13.0.0 and PyMuPDF 1.26.6. Image and numeric outputs regenerate offline. The PDFs and transcriptions remain available in the repository under their documented source terms.

```sh
python text-analysis/boundaries/stroke-endpoints/crops.py --output /tmp/voy-stroke-raster --sheets /tmp/voy-stroke-images
diff -u text-analysis/boundaries/stroke-endpoints/registration.csv /tmp/voy-stroke-raster/registration.csv
python text-analysis/boundaries/stroke-endpoints/score.py --input /tmp/voy-stroke-raster --output /tmp/voy-stroke-raster
python text-analysis/boundaries/stroke-endpoints/assets.py --sheets /tmp/voy-stroke-images --output /tmp/voy-stroke-assets
```
