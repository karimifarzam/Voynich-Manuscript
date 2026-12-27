# Find a study, a folio or a dataset

Start with the [six claims about a Jewish mystical reading](README.md). Use this index to locate the underlying documents and files. A link to a folder opens its studies, tables, images and code together. The [publication catalogue](publications/README.md) lists the downloadable reports.

## How the repository is arranged

Seven folders hold everything. Each opens on its own index page.

| Folder | What belongs there |
|---|---|
| [`inputs/`](inputs/README.md) | What the studies read: the facsimile, the two transcriptions and the comparison data. |
| [`folios/`](folios/README.md) | The manuscript page by page: every panel, written sign, picture, wheel, plant and missing leaf. |
| [`interpretation/`](interpretation/README.md) | Tests of particular proposals about what the book says or what it was for. |
| [`text-analysis/`](text-analysis/README.md) | Counts and experiments on the writing: the word index, internal patterns, decipherment attempts and word boundaries. |
| [`research/`](research/README.md) | The hypothesis and its evidence reviews, the reports and notes behind them, protocols and picture credits. |
| [`publications/`](publications/README.md) | Finished PDFs, the web guide, the three imagined readings and the files that build them, and the essay-writing app. |
| [`scripts/`](scripts/README.md) | The command that replays the numerical studies, with its lists of inputs and expected tables. |

## Inputs: the manuscript and comparison data

| Folder | What to use it for |
|---|---|
| [Facsimile](inputs/facsimile/) | Original 209-image PDF. The [scan register](inputs/facsimile/scan-register.csv) and [panel reader](folios/reader/) locate details when a scan includes several panels. |
| [Transcriptions](inputs/transcriptions/) | The Takahashi (IT) and Zandbergen–Landini (ZL) readings used throughout. |
| [Additional inputs](inputs/) | [Word rectangles](inputs/geometry/), [comparison Latin texts](inputs/latin/), [language samples and control texts](inputs/languages/NOTICE.md), [reader judgments about spacing](inputs/reader-spaces/) and [a modern text with a known message](inputs/voynichizer/). |

## Folios: the writing or image on a particular page

| Folder | Contents |
|---|---|
| [Panel reader](folios/reader/) | [Eight section-by-section guides](folios/reader/sections/), transcribed passages, and a [259-page illustrated atlas](folios/reader-atlas.pdf). |
| [Written signs](folios/signs/) and [pictorial motifs](folios/motifs/) | Inventories of transcribed marks and recurrent images, with positions, comparisons and alternatives. |
| [Botany](folios/botany/) | Whole plants, detached parts and containers. [Full specimen portraits](folios/botany/herbal.md) · [Pharmaceutical arrays](folios/botany/pharmaceutical.md) |
| [Wheels](folios/wheels/) and [zodiac sequence](folios/zodiac-sequence/) | Diagram inventory, sector inscriptions, extant zodiac panels, and the Scorpio identification. |
| [Baths and text](folios/baths-text/) | People, objects, channels and their labels. [D’Imperio’s published figure inventory](folios/baths-text/dimperio/) |
| [Historical pictures](folios/comparisons/) | Manuscript images with identified subjects to compare against Voynich drawings. |
| [Losses](folios/losses/) and [calibration](folios/calibration/) | Physical evidence for missing leaves and a test of predictions made from neighboring images. |
| [Reconstructions](folios/reconstructions/) | Conjectural replacements for 28 missing sides, with [illustration sources](folios/reconstructions/art-sources.csv), [art](folios/reconstructions/art/) and [font and glyph mapping](folios/reconstructions/fonts/). |

## Interpretation: Jewish, magical and medical proposals

Each folder states a proposal, the sources behind it and a test against the manuscript. The [interpretation index](interpretation/README.md) sorts them by what you are looking at on the page.

| Folder | Comparisons and tests |
|---|---|
| [Hannig’s proposed Hebrew](interpretation/hannig/) | [Opening and cited authorities](interpretation/hannig/opening/) · [Testing a verb prefix](interpretation/hannig/test/) |
| [Skinner’s Jewish physician proposal](interpretation/skinner-claim/) | [Baths and other readers of the imagery](interpretation/skinner-claim/baths.md) · [Plant heading test](interpretation/skinner-claim/headings/) |
| [Jewish mysticism](interpretation/jewish-mysticism/) | [Sefirotic diagrams](interpretation/jewish-mysticism/diagrams/) · [Gates of Light](interpretation/jewish-mysticism/gates/) · [Rose](interpretation/jewish-mysticism/rose/) · [Zodiac counts](interpretation/jewish-mysticism/zodiac/) · [Acrostics](interpretation/jewish-mysticism/acrostic/) · [Divine names](interpretation/jewish-mysticism/names/) and their [cyclic order](interpretation/jewish-mysticism/names/cyclic/) |
| [Language hypotheses](research/hypothesis/language-ranking/) | A qualitative ranking, the Hebrew and Jewish Aramaic comparison across eight sections, and both reports with their tables. |
| [Hebrew language ranking](interpretation/hebrew-ranking/) | The published word-pattern ranking rerun on the whole text, with a cipher of Latin and generated text as controls. |
| [Name lists on the wheels](interpretation/celestial-lists/) | Ordered Jewish, Latin and Arabic name lists compared with the order of labels on eight wheel diagrams. |
| [Research report on further support](research/reports/) | [New points for each of the six claims](research/reports/jewish-handbook-new-evidence.md), with the [notes behind it](research/notes/jewish-handbook-new-evidence/). |
| [The divine feminine](interpretation/feminine/) | [Ritual roles in the pools](interpretation/feminine/pools/) · [Proposed Hebrew names](interpretation/feminine/test/) · [Mandaean comparison](interpretation/feminine/mandaean.md) |
| [Mandaean origin](interpretation/mandaean-origin/) | [Historical route and provenance](interpretation/mandaean-origin/history.md) · [Baptism, judgment and Flood stories](interpretation/mandaean-origin/scenes/) · [Mandaic sign names](interpretation/mandaean-origin/zodiac/) · [Star calendar and sanctuaries](interpretation/mandaean-origin/wheels/) · [North Star and instrument](interpretation/mandaean-origin/pole/) · [Prayer formulas](interpretation/mandaean-origin/formulas/) · [St John’s wort and remedies](interpretation/mandaean-origin/herb/) |
| [Bridal plants](interpretation/bridal-plants/) | [Gestures across all illustrated bathing pages](interpretation/bridal-plants/figures/) · [Two Hebrew quotations](interpretation/bridal-plants/phrases/) |
| [Bridal ornaments](interpretation/bridal-ornaments/) | [Counts of people, stars and labels](interpretation/bridal-ornaments/counts/) · [Biblical book names](interpretation/bridal-ornaments/books/) · [Prayer text](interpretation/bridal-ornaments/prayer/) |
| [Sukkot and plant symbolism](interpretation/sukkot/) | [Herbal features](interpretation/sukkot/herbal/) · [Four plant names](interpretation/sukkot/names/) · [Water diagrams](interpretation/sukkot/water/) · [Libra and other signs](interpretation/sukkot/connections/) · [Where the form okol occurs](interpretation/sukkot/okol/) |
| [Sefer ha-Razim](interpretation/sefer-ha-razim/) | [Three bathing panels](interpretation/sefer-ha-razim/visual/) · [Celestial bands](interpretation/sefer-ha-razim/text/) · [Monthly names and variants](interpretation/sefer-ha-razim/month-names/) |
| [Astromagia and ciphers](interpretation/astromagia-ciphers/) | [Historical cipher pages](interpretation/astromagia-ciphers/comparison/) · [Fontana control](interpretation/astromagia-ciphers/test/) · [Degree codes](interpretation/astromagia-ciphers/degrees/) and [prefixes](interpretation/astromagia-ciphers/prefix/) · [Invocations](interpretation/astromagia-ciphers/formula/) · [Uncertain spaces](interpretation/astromagia-ciphers/spacing/) |
| [Pleiades and the Flood](interpretation/pleiades/) | [Historical images](interpretation/pleiades/images/) · [Cluster geometry](interpretation/pleiades/geometry/) · [Candidate labels](interpretation/pleiades/text/) |
| [Purpose of the book](interpretation/purpose/) | Flood, purification, concealed magic and health manuals. [Picture-label recurrence](interpretation/purpose/test/) · [Seal geometry](interpretation/purpose/seal/) |
| [Comparative ranking](interpretation/ranking/) | [Readable books with known uses](interpretation/ranking/comparators/) · [Physical gatherings](interpretation/ranking/gatherings/) · [Recurrence inside entries](interpretation/ranking/test/) |

## Text analysis: frequencies, decipherment and controls

| Folder | How to follow the work |
|---|---|
| [Word index and associations](text-analysis/lexicon/) | [Concordance tables and database](text-analysis/lexicon/index-data/) · [Offline explorer](text-analysis/lexicon/explorer/) · [Vector data](text-analysis/lexicon/vector-data/) · [Word order](text-analysis/lexicon/order/) · [Word roles](text-analysis/lexicon/role/) · [Spacing](text-analysis/lexicon/spacing/) · [Planetary names](text-analysis/lexicon/anchors/) · [Predictions for unseen plant images](text-analysis/lexicon/transfer/) |
| [Corpus counts](text-analysis/corpus/) | Frequencies and section comparisons. [Mixed herbal and pharmaceutical gathering](text-analysis/corpus/mixed-quire/) |
| [Candidate readings for plant labels](text-analysis/cribs/) | Check the method and the root-and-figure comparison plate. |
| [Internal patterns](text-analysis/patterns/) | [Starred entries](text-analysis/patterns/entries/) · [Labels](text-analysis/patterns/labels/) · [Phrases](text-analysis/patterns/phrases/) · [Plant captions](text-analysis/patterns/plant/) · [Joined pools](text-analysis/patterns/pools/) · [Sign forms](text-analysis/patterns/signs/) · [Cross-section transfer](text-analysis/patterns/transfer/) · [Zodiac](text-analysis/patterns/zodiac/) |
| [Decipherment experiments](text-analysis/decipherment/) | [Historical precedents](text-analysis/decipherment/historical/) · [Names](text-analysis/decipherment/names/) · [Calendar](text-analysis/decipherment/calendar/) · [Objects](text-analysis/decipherment/objects/) · [Paradigms](text-analysis/decipherment/paradigms/) · [Rings](text-analysis/decipherment/ring/) · [Statistical controls](text-analysis/decipherment/nulls/) |
| [Writing and word boundaries](text-analysis/boundaries/) | [Reader study](text-analysis/boundaries/reader-spaces/) · [Matched disputed and agreed spaces](text-analysis/boundaries/matched-pairs/) · [Locating the ink](text-analysis/boundaries/ink/) · [Gap measurements](text-analysis/boundaries/ink-width/) · [Full-line comparison](text-analysis/boundaries/line-width/) · [Stroke endpoints](text-analysis/boundaries/stroke-endpoints/) · [Width model](text-analysis/boundaries/width-model/) · [Glyph shapes](text-analysis/boundaries/shape-transfer/) · [Word placement](text-analysis/boundaries/placement-transfer/) · [New word forms](text-analysis/boundaries/productivity/) · [Known-message experiments](text-analysis/boundaries/message-controls/) |

## Research: hypothesis, reports and sources

| Folder | What to use it for |
|---|---|
| [Research](research/) | [Hypothesis and four evidence reviews](research/hypothesis/), [five source reviews](research/knowledge-base/), [experimental protocols](research/protocols/) and [historical image sources](research/visual-sources/). Image credits are grouped by [baths](research/visual-sources/baths/), [cosmos](research/visual-sources/cosmos/), [herbals](research/visual-sources/herbal/), [script](research/visual-sources/script/) and [zodiac](research/visual-sources/zodiac/). |
| [Research notes](research/notes/) and [reports](research/reports/) | Source research for the hypothesis. [One report](research/reports/jewish-mystical-handbook-evidence.md) weighs the sources for and against each claim, with [five topic files](research/notes/jewish-mystical-handbook-evidence/) of quotations and links. A [second report](research/reports/jewish-handbook-new-evidence.md) grades new tests and further support. [Notes on plants, gardens and trees in Kabbalah](research/notes/plants-as-kabbalistic-garden/kabbalah_plants_and_sefirot.md) give the sources behind the reading of the plant pages as a garden. |

## Publications: reports, guides and imagined readings

| Folder | What to use it for |
|---|---|
| [Reports](publications/pdf/) and [their sources](publications/source/) | Download a finished report or find the script that typesets it. [Catalogue of every PDF](publications/README.md) · [Report artwork](publications/source/art/) |
| [Imagined mystical editions](publications/mystical-reading/) | Three side-by-side PDFs with indexes and editable passages. Choose the [first edition](publications/mystical-reading/README.md), [Astra’s illustrated notebook](publications/mystical-reading/astra/README.md) or [*The Six Gates*](publications/mystical-reading/six-gates/), which was written independently. |
| [Web guide](publications/web-guide/) | Illustrated web introduction, with [photographs used in the guide](publications/web-guide/img/). |
| [Scriptorium](publications/scriptorium/README.md) | A writing app: a block editor with [the research report on the evidence](research/reports/jewish-mystical-handbook-evidence.md) beside the page as a reference and Claude on hand. Source and build instructions. |

## Scripts: replay and checks

| Folder | What to use it for |
|---|---|
| [Scripts](scripts/) | Run the numerical studies and check the documentation. [Environment and commands](research/REPRODUCING.md) · [Expected tables](scripts/expected-tables.csv) · [Input checksums](scripts/input-sha256.txt) |

## If you have an older link

The folders were regrouped in December 2026. Nothing was deleted, and file names inside each study are unchanged except where noted.

| Was | Now |
|---|---|
| `facsimile/`, `transcriptions/`, `scan-register.csv` | `inputs/facsimile/`, `inputs/transcriptions/`, `inputs/facsimile/scan-register.csv` |
| `interpretation/` folders `reader`, `signs`, `motifs`, `botany`, `wheels`, `zodiac-sequence`, `baths-text`, `comparisons`, `losses`, `calibration` and `reconstructions`, with `reader-atlas.pdf` and `verify.py` | `folios/` |
| `boundaries/`, `corpus/`, `cribs/`, `decipherment/`, `lexicon/`, `patterns/` | `text-analysis/` |
| `reports/`, `research_notes/`, `source-guide.csv` | `research/reports/`, `research/notes/`, `research/source-guide.csv`. The report files and note folders now have short lowercase names. |
| The nine PDFs at the top level | `publications/pdf/` |
| `publication/` | `publications/source/`, with the catalogue at `publications/README.md` |
| `visual-guide/` | `publications/web-guide/` |
| `mystical-reading/` | `publications/mystical-reading/` |
| `research/expected-tables.csv`, `research/input-sha256.txt` | `scripts/` |

The fifteen studies that stay in `interpretation/` keep their paths.
