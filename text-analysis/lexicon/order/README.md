# Which word comes first on unseen pages?

After training on even quires, the preferred direction of a recurring pair predicted its orientation on **60.1% of 504 eligible occurrences** in IT and **56.5% of 302** in ZL. Training only on each word’s average position on a line yielded 51.2% and 46.7%. The test concerns a small, measurable part of the script: two unequal words inside an uninterrupted run of four plain tokens separated by clear spaces, with enough training evidence for that particular pair. [Fixed method](DESIGN.md) · [Numerical results](order-summary.csv)

| Reading | Supported training pairs | Distinct pairs also tested | Sites scored / eligible internal sites on odd quires | Pair rule | Word-position rule | Whole-quire reversal probability for their difference |
|---|---:|---:|---:|---:|---:|---:|
| Takahashi (IT) | 132 | 106 | 504 / 8,972 | 60.1% | 51.2% | .0117 |
| Zandbergen–Landini (ZL) | 85 | 70 | 302 / 6,639 | 56.5% | 46.7% | .0039 |

**An example across the two halves.** In the even quires, IT has 24 instances of `or aiin` against one of `aiin or` in qualifying positions. Odd quires give 19 against four. ZL has nine against zero in training and 13 against two on test. Both editions’ first held-out example is **f20v, line 4**. Its spelling is also the focus of Gheuens’s independent spacing study. These numbers describe the selected two-group occurrences. Other parts of the manuscript combine the same glyphs into a single group or have a doubtful space. [All 217 training candidates and test counts](directions.csv) · [Yale folio register](../index-data/folio-scans.csv) · [Original spacing study and actual votes](../../boundaries/reader-spaces/video-walkthrough.md)

**An example against the prediction.** On even quires the most frequent eligible ZL pair was `qokeedy` with `qokeey`. Nine of its 16 appearances put `qokeey` first; its sole held-out appearance has the opposite order on f84r.17. Training ties throughout the test receive half credit. Quire 13 contributes 359 IT and 218 ZL sites. Excluding it gives 73.8% and 76.2% respectively, based on fewer and differently composed quires. The original estimates and all their quire contributions are available. [Quire results](by-quire.csv)

The [complete bigram inventory](observed-bigrams.csv.gz) also covers labels and other loci, adjacent identical words, and doubtful boundaries. For instance, the clear-space IT counts across that broader inventory include `or aiin` **53**, `chol daiin` **35**, and `chol chol` **21**. Counts are separate by edition and separator. Look up either word in the [concordance](../INDEX.md) to inspect every locus. Run `python text-analysis/lexicon/order/compare.py --output build/lexicon-order` from the root to reproduce the tables.
