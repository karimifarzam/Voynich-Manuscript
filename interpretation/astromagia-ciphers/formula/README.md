# An exact test of a fourteen-letter Hebrew inscription

The fourteen-letter mezuzah inscription supplies a target known independently of the Voynich text. A European mezuzah model preserves the three Hebrew words יהוה אלהינו יהוה in a shifted alphabet as כוזו במוכסז כוזו. Each word boundary survives, and each repeated letter remains the same sign wherever it appears. The corresponding six-sign pattern in reading order is **ABCB DEBAFC ABCB**. Any consistent one-to-one alphabet replacement must preserve every equality and every distinction in this pattern. [Historical witness, key and sources](../hebrew.md) · [Cambridge mezuzah with the encrypted formula, figure 5](https://www.lib.cam.ac.uk/collections/departments/taylor-schechter-genizah-research-unit/fragment-month/fotm-2025/fragment-9)

**No eligible Voynich prose triple matched.** Several passages have the right word lengths and repeat the entire first word, but every one fails the next constraint. Even the four-sign outer word fails to reproduce the Hebrew letter repetitions. For example, both editions at f75r.40 read `shedy qokain shedy`. With conventional EVA grouping, `sh e d y` has four distinct signs. The Hebrew outer word has three distinct letters, with the second equal to the fourth. Reversing the entire phrase and word order also yields zero matches. [Every candidate with matching outer words and its exact address](candidates.csv)

| Reading | Sign units | Eligible within one line | Lengths 4/6/4 | First word equals third | Eligible across two lines | Lengths 4/6/4 | First word equals third |
|---|---|---:|---:|---:|---:|---:|---:|
| IT, split | Grouped | 24,453 | 236 | 10 | 6,065 | 46 | 1 |
| IT, split | Constituent | 24,453 | 129 | 8 | 6,065 | 33 | 1 |
| ZL, split | Grouped | 23,139 | 208 | 9 | 5,136 | 34 | 0 |
| ZL, split | Constituent | 23,139 | 112 | 7 | 5,136 | 26 | 1 |
| ZL, doubtful gaps joined | Grouped | 20,824 | 196 | 9 | 5,078 | 36 | 0 |
| ZL, doubtful gaps joined | Constituent | 20,824 | 102 | 7 | 5,078 | 22 | 1 |

The two span columns are disjoint within each reading. Rows reuse the same manuscript and overlapping triples. Across-line counts require an explicitly opened and closed paragraph on one panel, consecutive P0/P1 lines, and uninterrupted eligible words. The method omits labels, circular and radial inscriptions, uncertain readings, triples spanning three lines, and arbitrary splits or joins. The negative result applies to **this exact spelling and encoding in the searched running text**. It cannot determine whether Hebrew, Jewish ritual traditions or other formulas influenced the manuscript. [Prespecified design](protocol.md) · [Full counts including both directions](summary.csv)

## Reproduce

Run `python interpretation/astromagia-ciphers/formula/search.py --output /tmp/voynich-formula` from the repository root. Only the Python standard library is required. The shared reader checks the hashes of both source editions. Grouped EVA treats `ch`, `sh` and each of the four bench-gallows combinations as one sign. Constituent EVA counts their component letters. Unclean tokens remain breaks throughout. Addresses use zero-based source slot numbers, including ranges for joined comma-separated readings. [Script](search.py) · [Source editions](../../../inputs/transcriptions)

The historical Hebrew shift and an invented six-sign alphabet both recover the target. Changing two signs in the middle of the synthetic phrase removes the hit despite retaining its word lengths and identical outer words. Additional fixtures exercise real IVTFF parsing within and across lines, a doubtful boundary, an illustration gap and a paragraph break. An independent SQLite count reproduced the eligible, length-matched and repeated-outer-word totals for both split editions within lines. [Control outputs](fixtures.csv)
