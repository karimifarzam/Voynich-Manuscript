# Rebuilding the illustrated reports

The original PDFs at the repository root are ready to read. To edit and typeset them, use Python 3.12, the dependencies below and the DejaVu Sans, Sans Bold, Sans Mono and Serif TrueType faces. On Debian or Ubuntu these are provided by `fonts-dejavu-core`. Set `VOYNICH_FONT_DIR` to their containing directory if they live outside the usual Linux location.

```sh
python -m pip install -r publication/requirements.txt
python publication/build.py
```

The visual guide is typeset differently from the other reports. It needs a Chrome or Chromium executable, found automatically on most systems or named with `VOYNICH_CHROME`, and uses the Inter and JetBrains Mono files kept in [fonts](fonts/README.md). It also reads `boundaries/matched-pairs/` and the other result tables, so rerun those analyses first. The intermediate HTML and image crops stay in `build/reports/visual-guide/` for inspection.

The build writes to `build/reports/` and uses the tracked facsimile, artwork, registers and plate sources. It renders the foundation survey (11 pages), the illustrated folio atlas (37), paired readings (12), the decipherment study (7), the boundary study (4), the writing-mechanism study (4), the ink-spacing and word-order study (4) and the visual guide (22). The atlas covers all 209 supplied images and ends with two larger comparison plates.

| Edit | Source |
|---|---|
| Historical survey and research citations | [survey.py](survey.py) and [sources.tsv](sources.tsv). The first column of the TSV gives the short citation identifiers used in the source. |
| Atlas entries and numbered scan links | [scan-register.csv](../scan-register.csv) and [atlas.py](atlas.py). Row order follows the facsimile. |
| Paired readings, cipher comparisons and conclusions | [paired.py](paired.py) |
| Historical decipherments and follow-up experiments | [decipherment.py](decipherment.py) |
| Visual guide | [visual_guide.py](visual_guide.py) writes the 22-page guide as one HTML document, crops every manuscript image from the facsimile, draws the charts from the repository tables and prints the result with headless Chromium. Text, crops and chart sources sit together, one block per page. [Typefaces](fonts/README.md) · [Image sources and credits](../research/visual-sources/README.md) |
| Ink spacing, reader judgments, spelling and word order | [spacing.py](spacing.py) uses the independently measured gaps, checked experiments and scan plate. |
| Writing-mechanism study and model comparisons | [mechanisms.py](mechanisms.py) uses the result tables and the reviewed image pilot. |
| Boundary study and its charts | [boundaries.py](boundaries.py). Text and charts read their numbers from the tables in [boundaries](../boundaries), so rerun those analyses first. Chart colours follow the edition: blue for Zandbergen–Landini, orange for Takahashi. |
| An individual annotated plate | The `plate_*.py` sources, named for the foldout, root, captions, pools, plant test and ring, preserve the crop coordinates and captions. The f66r marginal registrations and original overlays are in [decipherment/ring](../decipherment/ring). |
| Page order and appended plates | [build.py](build.py) |

Several report paragraphs quote numerical results as prose. When changing an experiment, update the relevant passage and rerun both the numerical replay and PDF build. PDF metadata can vary between builds. The original text and page links provide a stronger comparison than the entire PDF’s byte hash after re-typesetting. [Source credits](../research/SOURCES.md)
