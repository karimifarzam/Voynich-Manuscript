# The paired inscriptions above the figures on f75v

The artist drew ten upper-and-lower pairs of inscriptions under a blue canopy beside a row of figures. The pairings can be located before reading a single sign. None of the ten compartments gives a direct one-to-one spelling of both Hebrew names Leah and Rachel under the conventions tested. Across the row, inscriptions within a compartment are only slightly more alike than inscriptions paired arbitrarily. The difference is well within the range from rearrangements. [Original at Yale](https://collections.library.yale.edu/catalog/2002046?child_oid=1006209) · [Design fixed before calculation](design.md)

![Facsimile detail showing ten pairs of short inscriptions above and beside the figures, columns numbered left to right.](f75v-columns.jpg)

The numbers above the photograph identify columns of **writing**. A reader can group each upper and lower inscription even where the drawn figure is offset to the side. The geometry alone does not establish whether either inscription names a person, describes a state, or labels a part of the surrounding structure. The annotations in both editions put the twenty figure-associated loci in precisely these positions. [IT transcription](../../../inputs/transcriptions/IT2a-n.txt) · [ZL transcription and layout notes](../../../inputs/transcriptions/ZL3b-n.txt) · [Indexed table of all twenty loci](columns.csv)

## The two candidate names

Genesis 29:16 gives Leah as **לאה**, lamed–aleph–he, and Rachel as **רחל**, resh–het–lamed. They share only one written letter. It starts Leah and ends Rachel. If a single unknown substitution consistently assigns a different sign to each Hebrew letter, the combined six signs must have the pattern **A B C | D E A**. This tests the conjunction of two named people, the unpointed Hebrew spellings, the word boundaries and the substitution rule. The manuscript pages provide no key assigning Hebrew values to the signs. [Genesis 29:16 in Hebrew and English](https://www.sefaria.org/Genesis.29.16?lang=bi) · [Consonantal text and word-by-word analysis](https://www.biblehub.com/text/genesis/29-16.htm)

Only two drawn pairs have three signs in each word when conventional EVA benches count as single signs. Column 5 reads **`d l y` / `o r y`** (f75v.26–27). Column 6 reads **`o t y` / `l ch y`** (f75v.28–29). Both editions agree on both spellings. Each pair shares its **final** sign. That shared sign stays on the same end of both words when the text direction is reversed. Neither pair fits, whichever name is assigned to the upper inscription. Treating `ch` as two constituent characters leaves only column 5 at length 3+3, again with no fit. Of the 72 undrawn upper/lower combinations among the nine split-reading columns, four also have grouped length 3+3, and none fits. This makes the absent direct spelling a very narrow negative finding. It provides little leverage on what the scene means. [Every candidate and cross-column check](cross-pairs.csv)

## Do the actual pairs share spelling?

We measured the number of insertions, deletions and substitutions required to turn each upper spelling into its lower partner. Similarity is one minus that distance divided by the longer word length. A score of 1 means identical. We then reassigned the lower inscriptions while keeping the upper row unchanged. The local control permits exchanges only between originally numbered adjacent columns 1–2, 3–4, 5–6, 7–8, and 9–10. Both comparisons include the observed arrangement and count ties. [Exact totals for every reading](summary.csv)

| Reading, grouped signs | Eligible columns | Observed mean | Mean of all reassignments | Exact upper fraction | Mean under local exchanges | Local upper fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| IT and ZL, doubtful gaps split (same nine measured pairs) | 9 | .278 | .244 | .318 (115,524 / 362,880) | .291 | .750 (12 / 16) |
| ZL, doubtful gaps joined | 10 | .310 | .253 | .192 (697,164 / 3,628,800) | .300 | .438 (14 / 32) |

Column 3 explains the difference. IT separates `dal.dy` and `dal.shd` with clear gaps, so the one-word-per-level test excludes it. ZL gives `daldy` above `dal,shd`, with a doubtful gap below. Joining that gap supplies a conspicuously similar pair. The two editions both give column 7 as `dary` above `dal`, while column 8 reads `daldy` above `qoted`. No complete ordered pair repeats anywhere in the row under any tested reading. These examples show why repeated material deserves attention but is insufficient to assign familial or divine identities.

Ten drawn columns provide at most ten pairs, and the two editions transcribe the same ink. A word may be a title, an abbreviation, a different language, or a variable spelling. The apparent bodies can represent persons, stations or operations. The result leaves those possibilities open. It does not identify one figure as a mother, a child, or a particular divine aspect.

## Reproduce

Run `python interpretation/feminine/test/columns.py --output /tmp/voy-feminine` from the repository root with Python 3.10 or later. It verifies the bundled sources against the repository’s pinned checksums, checks a positive substitution and counterexamples, and writes `columns.csv`, `cross-pairs.csv` and `summary.csv`. The assignment distributions use exact integer scores. [Analysis script](columns.py) · [Shared reader and source checksums](../../../text-analysis/boundaries/ivtff.py)

Run `python interpretation/feminine/test/plate.py --output /tmp/voy-feminine` to regenerate the photograph with its numbered guide. It uses the included archive facsimile PDF, Poppler’s `pdftoppm`, Pillow and DejaVu Sans. The detail comes from PDF page 136, corresponding to Beinecke MS 408, f75v. [Plate script](plate.py) · [Original facsimile, scan 136](https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf#page=136)
