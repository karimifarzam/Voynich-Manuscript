# Find similar written forms

Open the [offline word explorer](explorer/word-explorer.html) for exact word, panel and occurrence lookup, or use the command below for full sparse-vector retrieval. Both read from the [released concordance](index-data/). For the browser version, download the [zipped HTML file](https://github.com/karimifarzam/Voynich-Manuscript/raw/refs/heads/main/text-analysis/lexicon/explorer/word-explorer.zip) and open the saved copy in a modern browser. Its search data are embedded in the file. No service, language model or internet connection is needed to search. The external folio links open scans online.

```sh
python -B text-analysis/lexicon/query.py qokedy --edition ZL
python -B text-analysis/lexicon/query.py qokedy --features context --occurrences all --format json
python -B text-analysis/lexicon/query.py '@169;' --edition ZL --scope all --features shape --vector all
```

The default reports each edition separately. The query gives the count, all panels with counts, the ordered units, unit multiplicities, five exact occurrences, observed immediate neighbors and eight forms with the highest cosine similarity. Use `--occurrences all` for every locus and `--format json` for zero-based token slots and positions, source-file line numbers, separators, raw token spellings, linked scans and full per-family contributions. Use `--neighbors 0` for exact lookup alone. The query treats `@169;` as a single extended sign in the broader view. The ZL edition has one standalone occurrence at f66r.24, slot 0. With spelling features alone, `@169;v` shares this first unit. The IT edition has a different reading there.

## What is indexed

Each row is a distinct, case-sensitive literal first-reading form within one edition and scope. Every raw slot is retained in determining positions, including omitted neighbors. ZL’s doubtful comma usually splits two tokens in this retrieval view. The separate comma-joined table in the concordance supports alternative counts. The default `clean` scope uses the repository’s strict plain-EVA rule. The optional `all` scope includes normalized first readings with uncertain signs, editorial alternatives, or marked ligatures. A literal first-reading match can be examined alongside its original source spelling. Additional proposed editorial readings are in the SQLite `alternatives` table. Pooling those as additional occurrences would count the same ink twice.

| Edition and scope | Distinct forms | Non-empty feature columns | Stored nonzero weights |
|---|---:|---:|---:|
| ZL clean | 7,457 | 15,698 | 303,084 |
| IT clean | 8,026 | 16,254 | 318,798 |
| ZL all first readings | 8,363 | 17,091 | 328,849 |
| IT all first readings | 8,150 | 16,495 | 322,086 |

## How cosine is calculated

| Feature family | Evidence available to each form |
|---|---|
| `page` | Count of occurrences on each exact folio or foldout panel |
| `layout` | Section, quire, transcriber’s Currier class and hand where available, exact locus kind, register, first/interior/last/sole token, relative third, paragraph markers and adjoining separator class |
| `neighbors` | The exact preceding and following clean form on the same locus across a clear or doubtful space, distinguished by direction and separator. Drawing gaps, unreadable tokens and locus boundaries block this feature. |
| `glyphs` | Each unit in the spelling, with its multiplicity. The six compound EVA groups `ckh`, `cth`, `cph`, `cfh`, `ch` and `sh` each count as one. Extended codes and transcription marks stay intact in the all-readings view. |
| `order` | Consecutive two- and three-unit sequences including explicit beginning and end markers |

For each feature, `c` is its frequency for this form, `df` counts distinct forms with the feature, and `N` is the vocabulary size of that edition and scope. The weight before normalization is `(1 + ln(c)) × (1 + ln((N + 1)/(df + 1)))`. Glyph counts describe the spelling once per type. Page, layout and neighbor counts accumulate over token occurrences. Each nonempty family receives equal squared weight in a row. Normalizing the entire row to unit length makes its dot product with another row equal to cosine similarity. Restricting the features renormalizes both rows. A query with no chosen feature yields no similar forms. The database stores all positive weights in compressed sparse row format, using 32-bit integers for columns and 32-bit floats for weights. NumPy retrieves exact neighbors over the complete candidate set.

Use `--features context` for page, layout and immediate neighbors, `--features shape` for glyphs and order, or give a custom list such as `--features neighbors,order`. Use `--vector all` to export all weights in the chosen profile. Each reported shared contribution is the product of the two normalized weights. The sum over all shared contributions equals cosine up to floating-point rounding. JSON also reports sums by family.

For example, ZL has 275 clean occurrences of `qokedy`. With all features, its nearest form is `qokeedy` (306 occurrences, cosine 0.779). With contextual features alone the nearest is also `qokeedy` (0.707), followed by `shedy` (0.691). Those rankings describe shared distribution and spelling. Words concentrated on the same pages can score highly on context alone, and a singleton supplies at most one observed neighbor per side. These scores have no established interpretation as shared meaning, translation or probabilities.

## Reproduce and check

```sh
python -B text-analysis/lexicon/vectors.py --output build/vector-data
python -B text-analysis/lexicon/vectors.py --check --output build/vector-data
python -B text-analysis/lexicon/query.py qokedy --vector-dir build/vector-data
python -B text-analysis/lexicon/explorer/build.py --output build/word-explorer.html
```

The check compares every vocabulary entry against SQLite, verifies every vector’s norm, and calculates the leading context cosine independently by looping over every candidate using scalar arithmetic. It also verifies that the shared contributions add to the retrieved score. Each vector file contains its source edition’s transcription checksum. The query checks that against the concordance. Building all four files took approximately four seconds in the development environment. A cold exact lookup with three vector neighbors took about 0.3 seconds in one edition.
