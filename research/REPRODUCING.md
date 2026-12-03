# Reproducing the analyses

The pinned environment is Python 3.12 with NumPy, lxml and Pillow at the versions in [requirements.txt](../requirements.txt). The earlier boundary release was also verified on Python 3.13 with NumPy 2.5. The quick check uses only the standard library. The primary scan, both IVTFF editions, normalized Latin controls, word rectangles, the human reader survey’s aggregate item file and the published Voynichizer fixture are included. The replay reads local files. The new fixed-seed simulation runs can take several minutes.

```sh
python3 scripts/reproduce.py quick
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py all
```

On Windows, activate the environment with `.venv\Scripts\activate`, or call the Python executable inside that directory directly. Run commands from the repository root. Use `python scripts/reproduce.py --help` for the available analyses.

## Which checks bear on the hypothesis?

- For a proposed Hebrew reading, use `hannig-prefix` for Hannig's grammar, `cipher-formula` for a fixed Hebrew inscription or `bridal-plant-phrases` for quotations about a flower and a well. Hauer and Kondrak's published language-ranking experiment uses different inputs and methods. [Hebrew evidence](hypothesis/hebrew-and-labels.md)
- For rare labels, run `label-census` for the shares of all words and label spellings in the README. Use `purpose-local` for same-panel reuse of plant, figure and star labels. The [concordance](../text-analysis/lexicon/INDEX.md) gives manuscript-wide occurrences of specific spellings.
- For zodiac and ritual identifications, `kabbalah-zodiac` compares named signs, `kabbalah-rose` tests the rose correspondence and `feminine-labels` checks proposed names at the pools. Historical arguments about motives for concealment depend on dated documents and provenance. [Historical case](hypothesis/concealment.md)

- For Mandaean comparisons, three registered commands below reproduce seven tables. Run `python interpretation/mandaean-origin/pole/check.py` for the two star readings and the four inner labels on f57v. The [19-face visual record](../interpretation/mandaean-origin/scenes/faces.csv) preserves the judgments for another reader to score.

## All replay commands

| Command after `python scripts/reproduce.py` | What it checks |
|---|---|
| `sukkot-connections`, `sukkot-plants`, `sukkot-names` | Compare figure, plant-fragment and zodiac labels in both editions, trace the f83r captions, validate all 129 herbal assessments, and test the historical Hebrew plant names under a common key. [Report and figures](../interpretation/sukkot/README.md) |
| `label-census` | Count label words, unique spellings and words confined to one herbal panel in both transcriptions. [Definitions and results](hypothesis/hebrew-and-labels.md) |
| `bridal-plant-phrases` | Search for the two Song of Songs phrases about flowers and water in the bathing gathering and the rest of the prose, across both transcriptions. [Design and results](../interpretation/bridal-plants/phrases/README.md) |
| `mandaean-zodiac`, `mandaean-formulas`, `mandaean-calendar` | Fix the proposed Taurus key and test nine other signs, check prayer-word positions in both transcriptions, and compare the calendar and its intercalation with all surviving sign totals. [Designs and results](../interpretation/mandaean-origin/README.md) |
| `bridal-counts`, `bridal-names`, `bridal-prayer` | Count complete picture groups, test Hebrew title and ornament lists on f68r2 and search continuous writing for a six-word prayer. [Source predictions and results](../interpretation/bridal-ornaments/README.md) |
| `feminine-labels` | Test Leah/Rachel against the paired labels on f75v in both editions and compare their spelling with every reassignment of lower labels. [Numbered image, controls and results](../interpretation/feminine/test/README.md) |
| `ranking-gatherings`, `ranking-entries` | Check illustration changes at numbered gathering edges and vocabulary recurrence across marked entries. [Ranking, methods and controls](../interpretation/ranking/README.md) |
| `purpose-local` | Compare figure, plant and star labels with the prose on their own panels and matched leaves in both editions, and replay the exact permutations. [Design and outcomes](../interpretation/purpose/test/README.md) |
| `hannig-prefix` | Compare Hannig’s proposed verbal prefix with Voynich running text, labels and two Hebrew controls. The [Claston comparison](../interpretation/hannig/opening/README.md) has a separate command for his original sign inventory. |
| `herbal-headings` | Compare the Paris herbal’s ordered plant captions and later headings with Voynich pharmaceutical and starred entry openings. |
| `kabbalah-names`, `kabbalah-gates`, `kabbalah-acrostic`, `kabbalah-zodiac`, `kabbalah-circles`, `kabbalah-rose` | Search the diagrams for consecutive names derived from Exodus, check letter inventory on f57v, test a Hebrew prayer’s word initials in the prose, and attempt the attested Hebrew zodiac names under one shared substitution, allow circular figure sequences, and compare the upper Rosettes roundel with the Zohar rose. |
| `cipher-degrees`, `cipher-degree-prefix`, `cipher-formula`, `cipher-spacing`, `cipher-fontana` | Check the Barberini Aries and Taurus degree codes as whole labels and as sign markers, search for a specific medieval Hebrew formula, compare alternating-word extraction across word divisions, and match word edges with three deciphered passages from Fontana. |
| `razim-names`, `razim-variants`, `razim-bands` | Test twelve named rulers against f67r2, compare variant spellings and all equal-size sets of suffix positions, and shuffle the zodiac labels within each drawn band. |
| `hebrew-ranking`, `celestial-lists` | Rank 369 language samples against the whole text and against control texts by word pattern, and compare ordered Jewish, Latin and Arabic name lists with the order of wheel labels. |
| `cluster-text`, `cluster-shape` | Search for the star-group and connector labels in both editions, and compare the original ink with two fixed astronomical templates. |
| `lost-sections`, `page-register`, `passage-register` | Hide surviving leaves to test section predictions and reconstruct the folio, scan, region and line indexes in the reading atlas. |
| `exact-spacing` | Compares disputed and agreed gaps at the same two glyphs in the same local context, retaining exclusions and both readers’ measurements. |
| `word-order`, `lexical-roles`, `planetary-bounds`, `visual-transfer` | Predict word order, identify masked Latin words, test zodiac names against historical degree tables, and predict a measured feature of held-out herbal images. |
| `stroke-endpoints`, `shape-transfer`, `placement-transfer` | Stroke widths at disputed cuts, held-out comparisons between glyph pairs and a whole-word placement test. |
| `line-width`, `reader-spaces` | Paired gaps on the same line and a crosswalk to independently hand-measured spaces. |
| `ink-width`, `width-model` | Two-reader space measurements from frozen audit inputs and the generator predictions at the very same positions. |
| `productive-spellings`, `mixed-quire`, `message-controls` | Spelling proposals, identifiable objects and controlled changes to a modern book with known plaintext. |
| `quick` | Gallows counts, the 17-place ring and the simultaneous zodiac-name search. |
| `q`, `endings`, `objects` | Word-boundary effects, held-out spelling families and the masked botanical judgments. |
| `calendar`, `names`, `ring-order`, `body-column`, `outer-column` | Separate hypotheses about readable names, ordinal positions and manuscript layout. |
| `junction`, `distance`, `registers`, `predict-q`, `labels-q` | The boundary study: the link between neighbouring words by kind of boundary and by measured gap, openings by context, prediction of `q` on held-out quires, and the label lookup with `q` ignored. |
| `published-generator`, `layout-generator`, `copying` | Public known-message fixture, conditions for reproducing edge dependence and a fitted copying control. |
| `variants`, `vertical`, `section-spelling` | Variation across a drawing, coordinate-aligned words across lines, and the eo spelling confound. |
| `ink-pilot` | Score all 111 image candidates using the archived measurements and masked judgments. Optional image re-extraction is documented in [the pilot method](../text-analysis/boundaries/ink/README.md). |
| `all` | All registered numerical analyses. The output names for each program are listed in the expected table inventory. |

The runner verifies the source-input hashes, executes each original analysis in a fresh temporary directory, verifies the names of the output tables, and compares every CSV row and cell with the reference version. It tolerates platform line endings. A mismatch exits with a failing status. To keep intermediate files or alter a parameter, run the experiment’s original script with its documented arguments. The original CSVs remain available in Git. [Input hashes](../scripts/input-sha256.txt) · [Expected tables per analysis](../scripts/expected-tables.csv)

### Inspect one published result

```sh
python text-analysis/decipherment/nulls/q-prefix.py --inputs transcriptions --output build/q
```

Open `build/q/matched-tests.csv` for the randomization results and `build/q/character-counts.csv` for the counts by edge character. Start with the ZL split-spaces rows that match the same base, position and paragraph-opening status. Compare the IT rows separately.

### What comes from observation

The word rectangles used by `distance` are a semi-automated reading of the page images by the voynichese.com project. They are an input, like the transliterations. [Licence and limits](../inputs/geometry/NOTICE.md)

The 209 scan notes, the folio crosswalk, caption-to-object assignments, masked ratings and marked positions of the f66r columns are human- or AI-interpreted inputs. Recalculating a statistic checks the analysis conditional on those inputs. It does not recreate the historical act of writing or yield a second independent set of image judgments. The [blank image sheets and scoring criteria](../text-analysis/decipherment/objects) let a fresh reader score the images before opening the key.

To regenerate those sheets in a new directory with the optional image dependencies installed:

```sh
python text-analysis/decipherment/objects/make_blind_sheets.py inputs/facsimile/Voynich_Manuscript.pdf build/blind
```

The [PDF build](../publications/README.md) has a separate command. The repository keeps the published PDFs alongside their editable sources so reading the reports requires no setup.

For an independent pixel rebuild and a new visual reading, use the [full-line ink audit](../text-analysis/boundaries/ink-width/README.md). The primary offline runner replays the archived measurements and reader decisions. For independent recovery of the modern message from all ten perturbed or original files, use the [separate upstream decoder instructions](../text-analysis/boundaries/message-controls/README.md). The main runner checks the perturbations and their edge statistics without requiring the upstream decoder.

## Word atlas and vector database

Run `python text-analysis/lexicon/verify.py` to rebuild the concordance exports from the pinned transcriptions, rebuild and numerically check the four sparse vector indexes, and regenerate the offline explorer. Run `python scripts/reproduce.py all` for the registered experiments. The optional `python text-analysis/lexicon/plot_atlas.py` rebuilds the frequent-word panel list and the section-frequency plot with Matplotlib. Study-specific instructions cover recounting native image pixels and reconstructing the spacing specimens. [Word atlas](../text-analysis/lexicon/README.md) · [Corpus and SQL](../text-analysis/lexicon/INDEX.md) · [Vector queries](../text-analysis/lexicon/VECTORS.md)
