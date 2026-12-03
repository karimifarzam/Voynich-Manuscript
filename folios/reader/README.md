# Find a page, a passage or a picture

[Open the 259-page illustrated atlas](../reader-atlas.pdf) · [Read the interpretation of the whole manuscript](../../interpretation/README.md) · [Find a missing folio](../losses/README.md)

| Read the panels in manuscript order within each section | Panels |
|---|---:|
| [Herbal plates](sections/herbal.md) | 129 |
| [Astronomical diagrams](sections/astronomical.md) | 8 |
| [Zodiac](sections/zodiac.md) | 12 |
| [Figures, pools and channels](sections/biological.md) | 19 |
| [Cosmological diagrams, including the Rosettes](sections/cosmological.md) | 11 |
| [Ingredients and containers](sections/pharmaceutical.md) | 16 |
| [Starred passages](sections/stars.md) | 25 |
| [Other text and marginal writing](sections/text.md) | 7 |

Choose a panel at the top of any section. Each entry distinguishes visible evidence, a proposed use and another possible explanation. Its passage table identifies physical blocks or individual placements. An entire block of running text may have only a page-level hypothesis. English wording in these guides describes a use of the layout. Literal medieval wording is unknown. The underlying ZL and IT records sometimes disagree about how much writing belongs to the block or which signs it contains. [Every region](regions.csv) · [Every text locus, both editions](loci.csv.gz)

## How the crosswalk works

- **Photographs.** The 209 supplied PDF images include five shots of the binding or flyleaves. Several exposures encompass foldouts. The left and right parts of ZL f101v appear in separate frames, 179 and 180. The Cancer motif on f72r3 requires a separately published unfolded Yale photograph. [Scan-to-panel crosswalk](scans.csv) · [F101v](sections/pharmaceutical.md#f101v) · [Cancer image and explanation](../../publications/pdf/foldout-supplement.pdf)
- **Panels.** The 227 catalogue keys use ZL's panel division, including the opened Rosettes face as `fRos`. IT transcribes 225 of the same panel keys. A visually dominant section label gives each panel one location in the contents. The 253 region records retain additional interpretations of particular areas, including 20 for the Rosettes. [Panel list and counts](panels.csv) · [Rosettes region map](../wheels/README.md)
- **Text.** A *locus* means an address in one transcription, which may be one line, a label, an arc or a radius. The 5,385 ZL and 5,214 IT loci yield 2,035 and 1,905 local reading units respectively. On each panel we group consecutive paragraph lines until a paragraph start, an explicit end, an intervening non-prose inscription, or the end of the panel. Each other inscription is indexed on its own. The result covers every indexed locus once per edition. It preserves editorial traversal and source-line numbers. A drawing can interrupt a line, and a physical layout can admit other traversals. [All reading units with full within-unit repetitions](passages.csv.gz) · [Literal IVTFF sources](../../inputs/transcriptions/)
- **Forms.** The visible passage table gives the first and last *clean* forms and up to three most frequent repeated spellings per unit, with ties in order of first occurrence. Slots include uncertain readings. A repeated spelling can cross an uncertain boundary under a different convention. The CSV retains all clean repetitions. Readers can switch spacing convention in the existing atlas. [Word frequency, order and vectors](../../text-analysis/lexicon/README.md) · [Editorial symbols](../signs/editorial-notation.csv)
- **Pictorial and written signs.** The new written-sign register covers both editions' plain and exceptional encodings, including entries only mentioned by an editor. The motif register covers 45 representative visual types with exact locations, alternative readings and reference works. There is no accepted historical inventory of unique pictures or writing characters. [Sign-by-sign catalogue](../signs/CATALOG.md) · [Picture dictionary](../motifs/README.md)

## How to update or check a reading

Edit the folio source appropriate to the image, then rebuild the crosswalk, section guides and PDF. The region CSV records the source of each entry. A correction to a known foldout should be checked against all adjoining exposures. [Botanical sources and layout](../botany/README.md) · [Figure and prose records](../baths-text/README.md) · [Wheels and other diagrams](../wheels/README.md)

```sh
python folios/reader/build.py
python folios/reader/passages.py
python -m pip install -r publications/source/requirements.txt
python folios/reader/atlas.py
python scripts/reproduce.py page-register
python scripts/reproduce.py passage-register
python scripts/reproduce.py lost-sections
python folios/verify.py
```

The text tables use the Python standard library. The optional PDF renderer uses the publication dependencies and DejaVu fonts. The image gallery for lost folios has independent checks of source words, invented forms and page count. [Repository reproduction guide](../../research/REPRODUCING.md) · [Gallery checks and source images](../reconstructions/README.md)

## Search trail

The [Exa discovery ledger](search-results.csv) preserves the 98 ranked result slots from 18 searches by the project lead in this pass. The topic column summarizes the research question. A repeated URL records a result returned in more than one search. Specialist searches by the parallel researchers supplied further sources in their botanical, wheel, bath, written-sign and loss guides. The ledger gives a route back to the search results. The historical comparisons used for interpretation are documented with a specific folio or object, observation and limitation in the corresponding source tables. Search and source checks were made on 1 December 2026. [Seven comparison manuscripts](../comparisons/comparanda.csv) · [Botanical witnesses and vessels](../botany/sources.md) · [Wheels and star charts](../wheels/README.md) · [Baths and historical controls](../baths-text/comparisons.csv)
