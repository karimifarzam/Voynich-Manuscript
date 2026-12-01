# Do the f68r2 star captions spell 24 Hebrew book or ornament names?

**The 24 star captions cannot spell either complete list under the direct substitutions tested.** Both transcriptions mark 24 separate labels beside the interior stars of f68r2. Even allowing the 24 names in any order, two wholly unreadable captions, a choice of sourced spellings for every item and either reading direction, at most **10 of the 24 book names** or **7 of the 24 Isaiah expressions** could fit under the sign inventories tested. These are upper limits. A reader would still need one key that works for the remaining signs before claiming even one of these assignments. [Yale photograph](https://collections.library.yale.edu/catalog/2002046?child_oid=1006196) · [Caption readings](captions.csv) · [Design fixed before counting](design.md)

The lists of books are independent of the drawing. *Halakhot Gedolot* §76 names all 24 in succession, five books of Torah, eight Prophets and eleven Writings. Its distinctive titles include חומש שני, “second fifth,” for Exodus, and קינות, “laments,” for Lamentations. The work is Geonic and predates the Voynich parchment. Its precise date, authorship and recensions are debated. The test uses the specified Hebrew transcription, without assigning those exact spellings to a medieval autograph. The second list uses Mechon Mamre’s modern Hebrew index, and the third uses title cores from *Genesis Rabbah* 3:5 and *Bava Batra* 14b. For example, the historical §76 list and the Talmud give Joshua as **יהושע**, while Mechon Mamre’s index prints **יהושוע**. The extra *vav* stays in that column. [Full §76 list](https://shoresh.app/texts/Halakhot_Gedolot_76) · [Dating and recensions](https://www.encyclopedia.com/religion/encyclopedias-almanacs-transcripts-and-maps/halakhot-gedolot) · [Mechon Mamre](https://www.mechon-mamre.org/i/t/t0.htm) · [All tested names](titles.csv)

The ornament experiment uses the article’s specified selection of 21 expressions in Isaiah 3:18–23 and three further expressions in 3:24. One column retains conjunctions and articles. A second column strips those segmented prefixes and preserves the biblical plural or construct forms. Its entries are not dictionary lemmas. [Isaiah selection and source](../isaiah.md) · [All 24 expressions](ornaments.csv)

## What survives a comparison?

The first column requires the number of letters to match the number of signs. The second also requires repeated signs to occupy exactly the positions of repeated Hebrew letters within a caption. The third forces the common sign EVA `o` to represent **one Hebrew letter across all the captions** and checks its occurrences at every position. It still allows every other sign to take a different value in different captions. Every column allows each caption and each proposed name to be used only once.

| Vocabulary (24 items apiece) | Equal length, ZL / IT | Also equal repetition pattern, ZL / IT | Also one shared value for `o`, ZL / IT |
| --- | ---: | ---: | ---: |
| *Halakhot Gedolot* titles | 19 / 19 | 11 / 11 | 7 / 8 |
| Conventional Hebrew titles | 18 / 17 | 12 / 10 | 7 / 7 |
| Rabbinic title cores | 20 / 20 | 12 / 12 | 8 / 9 |
| Any of the three titles for each book | 23 / 22 | 14 / 13 | **10 / 10** |
| Isaiah expressions as written | 14 / 15 | 7 / 7 | 5 / 5 |
| Isaiah expressions with prefixes stripped | 16 / 15 | 8 / 7 | 6 / 6 |
| Either Isaiah form for each item | 21 / 21 | 10 / 9 | **7 / 7** |

Each entry is the largest bound seen across the declared sign and spelling conventions for that cell. Different cells can attain their maximum under different conventions. Allowing several distinct Voynich signs to represent the same Hebrew letter, while requiring each individual sign to retain its value within a caption and `o` to retain its value across captions, gives the same ceilings of 10 and 7 for the flexible lists. ZL and IT are readings of the same manuscript. Their agreement measures sensitivity to transcription choice.

Three details make the result possible to check by hand.

- **A single impossible caption.** Both editions give `oteool` at f68r2.16. Six signs, with the same sign at positions 1, 4 and 5, give the pattern **A B C A A D**. None of the supplied Hebrew book titles or Isaiah expressions has that complete pattern, in either direction, with or without merging Hebrew final letters. The three tested ways of counting signs all read this caption the same way.
- **A tempting three-letter fit.** IT reads f68r2.29 as `shchy`. Treating `sh` and `ch` as single signs gives three distinct signs. Both **רות** (Ruth) and **בשם** (the first addition from Isaiah 3:24) have three distinct letters. A fit to either isolated spelling has no power to choose between these explanations. ZL reads the same caption as `sheey`.
- **A simple whole-list limit.** In the ordinary bench-sign reading, at least 15 captions in each edition have an unambiguous initial `o` under the selected treatment of uncertainties. In the §76 list at most four titles start with any one Hebrew letter. Even without checking a second sign, a forward direct key can fit at most **9 + 4 = 13** of those titles. In reverse, at most seven end in the same letter, giving **9 + 7 = 16**. The full computation allows the uncertain captions more freedom and checks other sign positions too.

This rules out a fixed, direct spelling of the complete lists with the named representations. An identifying numeral, abbreviation, semantic emblem, paraphrase or materially different analysis of the Voynich signs would make other predictions. Such a proposal needs its own independently specified forms. The numerical parallel can still support a comparison of visual organization.

## Replay

From the repository root run `python interpretation/bridal-ornaments/books/compare.py --output /tmp/voynich-books`. Python’s standard library suffices. [compare.py](compare.py) reads both published transcription files and the two local vocabulary tables. It regenerates [captions.csv](captions.csv) (48 edition-specific readings) and [bounds.csv](bounds.csv) (336 combinations). The latter lists the individual items with no fully legible pattern-compatible caption in each particular combination. A wildcard can cover one such item. It cannot cover several at once.

The script checks an unordered known substitution and a case in which two locally valid assignments conflict over `o`. All 336 result rows were independently replayed with SciPy’s bipartite matcher in place of the standard-library matching routine and the two output files agreed byte for byte.
