# A concordance of both Voynich transcriptions

Find a spelling, see every position it occupies, read the surrounding line and open the manuscript scan. As a check, **daiin** occurs at **863 clean positions on 205 panels** in Takahashi (IT) and **847 on 206 panels** in Zandbergen–Landini (ZL). Both transcriptions first record it at f1r.4. Their counts describe two readings of the same manuscript. [SQLite download](index-data/concordance.sqlite3.gz) · [Word counts](index-data/words.csv.gz) · [Word counts by panel](index-data/word-pages.csv.gz)

| Edition | Transcribed panels | Loci | Original token slots | Clean positions | Distinct clean spellings | Grouped EVA sign occurrences |
|---|---:|---:|---:|---:|---:|---:|
| Takahashi 2a | 225 | 5,214 | 37,918 | 37,759 | 8,026 | 171,250 |
| Zandbergen–Landini 3b | 227 | 5,385 | 39,026 | 37,608 | 7,457 | 167,896 |

Each row in the occurrence table stands for one transcribed token at its original address. This includes running paragraphs, circular and radial text, labels, short paragraph-associated loci and uncertain readings. There are 1,045 label slots in IT and 1,199 in ZL. ZL alone supplies fRos and f116v. The index links the 227 manuscript panels to 204 distinct images in the 209-page Archive PDF. The other five images show covers and flyleaves. A folio can span multiple scans and a single scan can show multiple panels. [Complete occurrences](index-data/occurrences.csv.gz) · [Coverage by locus type](index-data/coverage-by-kind.csv) · [Links to PDF and Yale scans](index-data/folio-scans.csv)

## How many spellings recur?

A singleton, or hapax, has exactly one clean occurrence in the stated reading. The complete table separates forms that recur only on one panel from forms found on two or more panels. The “recurring tokens” column includes every appearance of each recurring spelling, including its first appearance. A panel is one catalogued folio face or foldout panel.

| Reading | Singletons | Types occurring at least twice | Recurring tokens / all clean tokens | Types on multiple panels |
|---|---:|---:|---:|---:|
| IT | 5,527 | 2,499 | 32,232 / 37,759 | 2,471 |
| ZL, doubtful spaces split | 5,056 | 2,401 | 32,552 / 37,608 | 2,381 |
| ZL, doubtful spaces joined | 6,060 | 2,439 | 28,807 / 34,867 | 2,414 |

Multiple-panel types are a subset of recurring types. For instance, the other 28 IT recurring types occur twice or more within a single panel, making up 62 token appearances. The frequency spectrum gives the exact clean count of each tied rank class, its first and last rank and cumulative token coverage from the most frequent form down. [Recurrence denominators and cases](index-data/recurrence-summary.csv) · [Full frequency and rank spectrum](index-data/frequency-spectrum.csv)

The clean inventories share 6,224 exact spelling strings between IT and ZL split, from a union of 9,259. With doubtful spaces joined in ZL, the overlap becomes 6,275 out of 10,250. A shared spelling can occur at different manuscript positions in the two editions. Joined and split rows describe alternative tokenizations of the same ZL file. [Cross-edition overlap, including token counts](index-data/shared-vocabulary.csv)

## Looking up an occurrence

The following example opens the bundled database read-only and lists the first three clean ZL occurrences of daiin. The full locus has the form `f1r.4`. Slots within a locus, panel order and position within the edition all start at zero. File line numbers start at one. All positions follow the edition's reading order. Reading order on a wheel or diagram follows an editorial convention.

```python
from lexicon.index import connect

db = connect()
for row in db.execute("""
    SELECT locus, slot, occurrence_number, gap_since_previous
    FROM occurrences
    WHERE edition = ? AND word = ? AND clean = 1
    ORDER BY edition_position LIMIT 3
""", ("ZL", "daiin")):
    print(tuple(row))
```

The first occurrence has no previous position. A recurrence distance of one means two consecutive original token slots. Distances count every original slot, including uncertain ones, and can cross a line or page boundary. For within-line adjacency, match on both edition and locus, require consecutive slots and inspect the second slot's separator. The register groups P0 and P1 as ordinary paragraph text and preserves all other types under their original IVTFF codes. [Manuscript loci and original markup](index-data/loci.csv.gz) · [Folio-level metadata](index-data/folios.csv)

## Which text is searchable?

The database retains every original slot in every extant locus recorded by the two source files. A clean reading consists of plain lowercase EVA letters with no transcriber uncertainty flags. Alternatives, explicit ligatures, special signs and unreadable material remain searchable in the original-slot table. ZL has 1,392 flagged readings and 26 additional unflagged slots with nonstandard characters, including apostrophes and uppercase I. IT has 159 flagged readings. Its source explicitly marks f89v2.26 as nonexistent. The exclusion table retains that source record. [Coverage and denominators](index-data/coverage.csv) · [Flag counts](index-data/coverage-by-flags.csv) · [Excluded source record](index-data/source-exclusions.csv)

At f1r.1, ZL slot 6 preserves `[cth:oto]res`. Its first reading is `cthres` and the alternative is `otores`. IT records `cthres` as clean at the same slot. The alternatives table enumerates the full spelling for each bracketed choice, including combinations when a token contains several brackets. The occurrence table counts that ZL slot once. Its raw token retains the brackets and the raw locus preserves comments, gap markers and paragraph markup. There are 828 additional bracket-derived ZL spellings across the book when counted by slot. [Alternatives by original slot](index-data/alternatives.csv.gz) · [Counts including flagged first readings](index-data/reading-counts.csv.gz) · [ZL source](../../inputs/transcriptions/ZL3b-n.txt) · [IT source](../../inputs/transcriptions/IT2a-n.txt)

A dot and a comma both delimit slots in the primary index. A comma marks a doubtful division, a dot marks a clear division, a caret marks the first token of a locus, and a hyphen represents a drawing or other interruption. The original IVTFF tag can be checked in the raw line. As a sensitivity check, combining every comma-linked run in ZL reduces 39,026 slots to **36,278 groups**, of which **34,867 are clean**, with **8,499 distinct clean spellings**. Under that rule daiin occurs 787 times on 205 panels. Each group retains both original endpoint slot numbers. IT records no comma delimiters. Neither rule decides how the writer conceptualized words. [Comma-joined locations](index-data/comma-joined.csv.gz) · [Comma-joined frequencies](index-data/comma-joined-words.csv.gz)

## Ordered signs within words

The reader treats `ch`, `sh`, `cth`, `ckh`, `cph` and `cfh` as units and splits the other lowercase EVA letters individually. The word table gives its ordered sign string and count, so `kshdor` is `k sh d o r`. The glyph tables count 28 observed units in clean IT and 31 in clean ZL. This grouping is a transcription convention. The source spells out the named tokens, and the convention implies no sound values. [Glyph frequencies and positions](index-data/glyph-statistics.csv) · [Glyphs by panel](index-data/glyph-pages.csv.gz) · [Ordered one-, two- and three-unit sequences](index-data/glyph-ngrams.csv.gz)

One-, two- and three-sign sequences are counted at each possible starting offset within each clean word. Overlapping sequences count separately. The tables report how many different spellings contain the sequence as well as the total number of occurrences. A sequence spanning a complete word counts as both initial and final. Internal counts require a sign on either side. For an individual glyph occurrence, join `glyph_occurrences` to the source position and order by edition position and zero-based glyph index. For example, to find all occurrences of the single grouped EVA sign `sh` on f95r1, use the query below.

```sql
SELECT word, locus, slot, glyph_index
FROM glyph_occurrences
WHERE edition='ZL' AND folio='f95r1' AND glyph='sh'
ORDER BY edition_position, glyph_index;
```

## Database and build

The occurrence table is keyed by edition, full locus and zero-based slot. `folios` identifies panels and `lines` keeps every extant source locus and its source-file line number. `words`, `word_pages` and `word_glyphs` hold the strict clean spelling inventory, local frequencies and sign positions within each spelling. `glyph_occurrences` expands sign positions back to manuscript locations. `glyph_ngrams`, `glyph_pages`, `comma_joined`, `comma_joined_words`, `alternatives`, `reading_counts`, `source_exclusions` and `folio_scans` support the alternate readings and cross-checks above. The table columns and keys are defined in the builder. [Index builder](index.py)

```sh
python text-analysis/lexicon/index.py --inputs transcriptions --output build/lexicon-index
gzip -dc build/lexicon-index/concordance.sqlite3.gz > build/lexicon-index/concordance.sqlite3
```

The first command rebuilds the database and all CSVs from the checksum-verified source editions and the scan register using the Python standard library. The second command makes a regular SQLite file for desktop tools. The builder checks every literal raw token against the existing IVTFF parser, reconciles source and index loci, verifies original slot continuity and clean word and glyph totals, and independently checks all recurrence intervals with SQLite window functions. Its gzip files omit timestamps. The reference build used Python 3.12 and SQLite 3.53.1. CSVs provide portable logical results across SQLite versions. [IVTFF format](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf) · [Raw-data checksums](../../scripts/input-sha256.txt)
