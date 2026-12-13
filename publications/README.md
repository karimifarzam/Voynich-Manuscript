# Illustrated reports, atlases and source files

Begin with the [six claims under investigation](../README.md). The reports below preserve the evidence and assessments from the studies that produced them. The historical and statistical updates are indexed in the [research notes](../research/README.md).

| Folder | Contents |
|---|---|
| [pdf](pdf/) | The nine finished reports. |
| [web-guide](web-guide/README.md) | The scrolling web guide to the six claims. |
| [mystical-reading](mystical-reading/README.md) | Three imagined readings set beside the manuscript images. They are conjecture, not translation. |
| [source](source/) | The scripts, artwork and typefaces that build the reports, the web guide and the essay page. |
| [scriptorium](scriptorium/README.md) | A writing app for drafting an essay by hand with the hypothesis essay open beside the page and Claude available for questions. |

## Find the right image or report

| Open the published file | What it shows | Source or data |
|---|---|---|
| [Voynich facsimile, 209 scans](../inputs/facsimile/Voynich_Manuscript.pdf) | Original page images, including covers and foldouts | [Scan-to-folio register](../inputs/facsimile/scan-register.csv) |
| [Folio atlas, 37 pages](pdf/folio-atlas.pdf) and [Cancer foldout supplement, 1 page](pdf/foldout-supplement.pdf) | A guide to the 209 scans and the hidden wheel on f72r | [Atlas source](source/atlas.py) · [Foldout plate](source/plate_foldout.py) |
| [Interpretive atlas, 259 pages](../folios/reader-atlas.pdf) | A proposed reading and alternative for each surviving catalogue panel | [Per-panel evidence and rebuild instructions](../folios/reader/README.md) |
| [Imagined mystical edition, 248 pages](mystical-reading/voynich-imagined-mystical-reading.pdf) | Each surviving manuscript panel beside original English prose under a Hebrew or Aramaic Kabbalistic premise | [Editorial premise, page index and rebuild](mystical-reading/README.md) |
| [The Garden and the Stars, 248 pages](mystical-reading/astra/voynich-astra.pdf) | Astra’s imagined English, with linked scenes, individual entries and mixed passages beside the manuscript images | [Reading guide, folio index and rebuild](mystical-reading/astra/README.md) |
| [The Six Gates, 302 sheets](mystical-reading/six-gates/six-gates.pdf) | A third conjectural reading, written independently, with 2,076 pieces of English beside all 209 scans | [Method, word table and scan index](mystical-reading/six-gates/README.md) |
| [Botanical contact sheets, 16 pages](../folios/botany/contact-sheets.pdf) and [conjectural missing leaves, 30 pages](../folios/reconstructions/missing-leaves.pdf) | The first PDF assembles surviving plant drawings. The second constructs hypothetical examples of the 28 missing sides. | [Plant comparisons](../folios/botany/README.md) · [Reconstruction method and sources](../folios/reconstructions/README.md) |
| [Visual guide, 36 pages](pdf/visual-guide.pdf), [essay](../research/hypothesis/essay.md) and [scrolling web guide](web-guide/README.md) | The PDF introduces the object, its seven kinds of page, the script, proposed readings and spacing measurements, then sets out the hypothesis as slides from page 22. The web guide sets out the six claims with their evidence | [Page-by-page notes](../research/VISUAL-GUIDE.md) · [Image credits](../research/visual-sources/README.md) · [PDF source](source/visual_guide.py) · [Essay source](source/essay.py) · [Typefaces](source/fonts/README.md) |
| [Foundation survey, 11 pages](pdf/voynich-study.pdf) | Dating, ownership, proposed readings and initial investigations | [Survey source](source/survey.py) · [Citations by identifier](source/sources.tsv) · [Later source audit](../research/KNOWLEDGE-BASE.md) |
| [Paired readings, 12 pages](pdf/paired-readings.pdf) | Recurring captions, plant fragments, connected basins and historical ciphers | [Report source](source/paired.py) · [Two plant captions](../text-analysis/patterns/plant/two-repeated-captions.pdf) · [Joined watercourses](../text-analysis/patterns/pools/paired-watercourses.pdf) · [Two root drawings](../text-analysis/cribs/figure-root-comparison.pdf) |
| [Decipherment study, 7 pages](pdf/decipherment-study.pdf) | Known decipherments and tests of proposed names, positions, shape matches and plants | [Report source](source/decipherment.py) · [Plant test plate](../text-analysis/decipherment/objects/plant-test-plate.pdf) |
| [Boundary study, 4 pages](pdf/boundary-study.pdf) and [writing mechanisms, 4 pages](pdf/mechanism-study.pdf) | Spelling at adjacent word edges and tests using generated text with a known message | [Boundary report source](source/boundaries.py) · [Mechanism report source](source/mechanisms.py) · [Data and interpretation](../text-analysis/boundaries/README.md) |
| [Spacing study, 4 pages](pdf/spacing-study.pdf) | Measured ink gaps, reader agreement and changes in word order | [Report source](source/spacing.py) · [Results with limitations](../research/SPACING.md) |

## Rebuild the original reports

From the repository root, use Python 3.12 and the DejaVu Sans, Sans Bold, Sans Mono and Serif TrueType fonts. On Debian and Ubuntu these come with `fonts-dejavu-core`. Set `VOYNICH_FONT_DIR` if those four fonts are installed elsewhere.

```sh
python -m pip install -r publications/source/requirements.txt
python publications/source/build.py
```

The [build script](source/build.py) writes eight reports and the individual plates to `build/reports/`. Copy a rebuilt report into [pdf](pdf/) to publish it. The [art folder](source/art/) holds the five source photographs and reproductions used in these early reports. The `plate_*.py` sources preserve the crop coordinates, annotations and drawing overlays. The ink measurements and result tables can be rerun separately. Changes to those tables may also require updating numbers quoted in the report prose. [Analysis replay](../research/REPRODUCING.md) · [Source credits](../research/SOURCES.md)

## Visual guide

Run `python publications/source/visual_guide.py` to rebuild the [visual guide](pdf/visual-guide.pdf). It is typeset differently from the other reports: the builder writes one HTML document, crops every manuscript image from the facsimile, draws the charts from the repository tables and prints the result with headless Chromium. It needs a Chrome or Chromium executable, found automatically on most systems or named with `VOYNICH_CHROME`, and uses the Inter and JetBrains Mono files kept in [fonts](source/fonts/README.md). The intermediate HTML and image crops stay in `build/reports/visual-guide/` for inspection. The builder also saves the two labelled diagrams of the hypothesis chapter, `visual-guide-two-pools.jpg` and `visual-guide-garden.jpg`. The essay uses copies of them, kept in the [hypothesis image folder](../research/visual-sources/hypothesis/README.md) as `two-pools-plate.jpg` and `garden-plate.jpg`.

## Essay

Run `python publications/source/essay.py` to typeset [the hypothesis essay](../research/hypothesis/essay.md) as a web page. The Markdown file is the only source for the text. The builder writes a page fragment and its pictures to `build/essay/`, and turns repository links into links to the public repository.

## Web guide

Run `python publications/source/web_guide.py` to rebuild the [web guide](web-guide/README.md). The [HTML template](source/web_guide.html) supplies the text, styles, the verdict label on each of the six claims and the reader's interpretation weights. The [builder](source/web_guide.py) reads the boundary counts, cuts three manuscript details from the facsimile and two existing plates, and renders the page. The verdict labels and weights are one reader's judgment of the [four evidence reviews](../research/hypothesis/README.md). They have no statistical calibration.
