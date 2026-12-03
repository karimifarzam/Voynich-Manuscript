# Concordance tables

Use [the schema and SQL examples](../INDEX.md) to query the [compressed SQLite database](concordance.sqlite3.gz). The CSV exports provide the same starting points without a database client.

| Look up | Table |
|---|---|
| Number of recurring spellings, one-offs and their shares of all occurrences | [Recurrence summary](recurrence-summary.csv) · [Full frequency spectrum](frequency-spectrum.csv) |
| Every occurrence with its edition, page, line and token slot | [Occurrences](occurrences.csv.gz) · [Raw loci](loci.csv.gz) · [Folio–scan map](folio-scans.csv) |
| Pages containing each written form | [Word–page counts](word-pages.csv.gz) |
| How editorial uncertainty changes counts | [Reading counts](reading-counts.csv.gz) · [Joined doubtful spaces](comma-joined.csv.gz) · [Exclusions](source-exclusions.csv) |
| The part of the text in picture captions | [Label census](../../corpus/label-census.csv) · [Definitions and interpretation](../../../research/hypothesis/hebrew-and-labels.md#3-how-much-of-the-text-is-a-one-off-label) |
