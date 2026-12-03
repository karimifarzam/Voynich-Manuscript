# Does a plant-fragment caption vocabulary transfer to other leaves?

A dictionary learned from quire 19 correctly predicted the pictured class for four of the six Q15 captions it recognized in Zandbergen–Landini. All six predictions were “fragment”. The other two spellings occurred beside containers. Of 70 eligible captions, 64 had no distinctive training spelling. The same dictionary found almost equal rates of fragment-caption words in layout- and spelling-matched pharmaceutical and herbal paragraphs in Q15. Takahashi's readings gave a larger paragraph difference. Subject and bifolium coincide throughout the matched quire. [Frozen protocol](../../../research/protocols/mixed-quire.md) · [Earlier section-spelling study](../section-spelling.md)

## Direct test against the pictures

IVTFF distinguishes captions located at herb fragments (Lf) and at containers (Lc). These categories describe a caption’s location. A container label might denote contents, preparation or another attribute. These experiments use the placement recorded by the editors. On f88r, rows of separate roots and leafy forms sit beside three ornate containers. On f99v, mainly root-like drawings sit beside four simpler containers. The two editions use the same manuscript and editorial locus categories. [IVTFF table 9](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf) · [f88r image](https://collections.library.yale.edu/catalog/2002046?child_oid=1037112) · [f99v image](https://collections.library.yale.edu/catalog/2002046?child_oid=1006247)

Using ZL, 129 of the 150 Q19 caption loci had one clean word. The training vocabulary contained 108 distinct forms recorded only beside fragments and 17 only beside vessels. In Q15, 70 of 84 loci qualified, comprising 52 fragments and 18 containers on six panels. A form seen in only one training class predicted the same class in the new quire. Forms absent or shared in training gave no prediction. The significance calculation randomly reassigns the *positions* called containers within a panel, keeping caption spellings and the number of containers fixed. The second calculation also fixes coarse spelling length and presence of literal EVA eo. Small one-sided p values would support transfer. [Each caption and its training evidence](caption-loci.csv) · [Exact distributions and counts](caption-transfer.csv)

| Edition and direction | Eligible positions on panels with both classes | Predictions made | Correct | Within-panel p | Panel, length and eo p |
|---|---:|---:|---:|---:|---:|
| Zandbergen–Landini, Q19 → Q15 | 70 | 6 | 4 | .871 | 1.000 |
| Takahashi, Q19 → Q15 | 72 | 7 | 5 | .805 | .933 |
| Zandbergen–Landini, Q15 → Q19 | 87 | 6 | 5 | .453 | .672 |
| Takahashi, Q15 → Q19 | 77 | 3 | 3 | .589 | .625 |

The reproducible counterexample is **otaldy**. Both editions give this spelling at Q19 f101v.2 in the upper row of plant fragments and at Q15 f88r.12 beside the second ornate container. This rules out the simple prediction that every instance of this written word labels the same broad pictured class. In the other direction, f88r.5 **otoky** and f88r.6 **otaly** recur at fragment positions f99v.9 and f99v.6. Both were already known and were included under the uniform rule. The other correct Q15 predictions in ZL were **okol** at f88r.15 and **otoldy** at f89r1.4. The other cross-class case, **otory** at f89v2.11, depends on the edition. [Folio 101v, both portions](https://voynich.nu/q19/index.html#f101v) · [f88r](https://collections.library.yale.edu/catalog/2002046?child_oid=1037112) · [f89r1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006233) · [Earlier masked object test](../../decipherment/objects/README.md)

## Ordinary paragraphs in the one mixed gathering

All four Q15 leaves are assigned Currier A and hand 1. The whole-plant leaves f87/f90 belong to bifolium O1. Both pharmaceutical leaves f88/f89 belong to bifolium O2. Folios 89 and 90 fold out. A photograph of the open quire shows fragment rows on f89v1 alongside larger individual plants on f90r. The case has two independent sheets at most, however many lines, captions or panels they contain. [Quire layout](https://voynich.nu/q15/index.html) · [Open leaves](https://collections.library.yale.edu/catalog/2002046?child_oid=1006235)

We scored the first eight clean, clearly separated, line-interior words from each of 27 ordinary paragraphs (4 on f87, 6 on f88, 11 on f89, 6 on f90). Each word was an opportunity to match a fragment-only caption spelling learned from Q19. For each pair of leaves we compared windows with the same number of eo words and the same single-line or multiline layout. We standardized each stratum by the smaller available count, then averaged the four comparable herbal–pharmaceutical leaf contrasts equally. All observed cross-class comparisons used multiline extraction; single-line herbal windows were unavailable. The pair weights sum to 11 matched windows per side in ZL or 9 in IT and can reuse a paragraph across leaf pairs. All 27 windows, their component lines and the contribution of every leaf pairing are recorded. [Windows and word strings](paragraph-windows.csv) · [Leaf pair contrasts](paragraph-pairs.csv) · [All assignments](paragraph-assignments.csv)

| Fragment-caption hits in pharmaceutical minus herbal windows | Rate difference, percentage points | Leaf allocations at least this high | Intact-bifolium allocations at least this high |
|---|---:|---:|---:|
| Zandbergen–Landini | +0.26 | 3/6 | 1/2 |
| Zandbergen–Landini, remove eo-bearing hits | −0.26 | 4/6 | 2/2 |
| Takahashi | +4.43 | 1/6 | 1/2 |
| Takahashi, remove eo-bearing hits | +3.39 | 1/6 | 1/2 |

On f88v, the paragraph starting at locus 21 contains **dam cheor** among its eight eligible words in both editions. The two spellings occur at fragment captions f99r.40 and f102v2.11. The candidate **chor** in the whole-plant window beginning f90v1.7 occurs as a fragment caption at f102v2.4 in ZL. Takahashi’s eight-word f90v1 window ends in **chol** and contributes zero hits. Across the 216 sampled word positions, zero training vessel-only forms recurred in either reading. Word forms recurring in ordinary prose and captions could have several functions. The matched data provide no stable estimate of a subject effect independent of the physical sheet and the transcriber. [f88v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006233) · [f99r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246) · [f102v2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006252) · [f90v1](https://collections.library.yale.edu/catalog/2002046?child_oid=1006237)

## Reproduce

From the repository root, run `python text-analysis/corpus/mixed-quire/analyze.py`. Use `--output DIRECTORY` (or `--out DIRECTORY`) to write the five CSVs elsewhere. The analysis uses the bundled checksum-verified ZL3b and IT2a editions and Python's standard library. Caption spellings are EVA transliterations. The panel permutations condition on observed spellings and class counts. They permit individual caption positions to vary and give no independent replication across sheets. The six leaf and two intact-sheet assignments provide exact reference fractions for this material. [Code](analyze.py) · [Transcriptions and documentation](https://voynich.nu/transcr.html)
