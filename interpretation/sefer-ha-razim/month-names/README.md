# Can twelve Voynich captions spell the twelve rulers of the months?

**At most one of twelve names fits at a time.** No single one-to-one substitution explains even two of the twelve whole captions in the published sequence of the fifth heaven. This includes names in nonadjacent positions under the same key. The result is identical in the Zandbergen–Landini and Takahashi transcriptions. An isolated match supplies no letter value. [Design fixed before scoring](DESIGN.md) · [All 384 configurations](results.csv) · [Manuscript photograph, right-hand wheel](https://collections.library.yale.edu/catalog/2002046?child_oid=1006194)

## Why these particular captions and names?

In the fifth heaven twelve enthroned rulers face the four directions in groups of three. Each governs a month. Their list runs from Nisan to Adar. Morgan’s Hebrew appendix, printed as a continuous sequence, confirms the row-by-row order of his English edition’s three-by-four table. The spellings are an edited source. Individual manuscripts can differ. [Morgan, pp. 73–74](https://dn710109.ca.archive.org/0/items/solomonic-cycle-magic/Sepher%20ha-Razim.pdf#page=83) · [Hebrew appendix, p. 90](https://dn710109.ca.archive.org/0/items/solomonic-cycle-magic/Sepher%20ha-Razim.pdf#page=100) · [Twelve spellings](names.csv)

Folio 67r2 has twelve divisions, each with a small face-like emblem, a few lines of text and a heading in red. We chose the series of twelve shorter *inner* captions, f67r2.52–63, classified as Ls in both transcriptions. The red headings are a separate series. IVTFF’s label classification gives a reproducible address. It supplies no identification of the things labelled. [Folio description](https://www.voynich.nu/q09/index.html#f67r2) · [ZL transcription](../../../inputs/transcriptions/ZL3b-n.txt) · [IT transcription](../../../inputs/transcriptions/IT2a-n.txt)

## What the result excludes

A one-to-one substitution must preserve the length of each spelling, the positions where a character repeats, and the values shared between different names. For example, if the first and last signs in a caption represent different letters, those same two signs must retain their values in the next caption. We allowed a key to fit *any* subset of the twelve names, including non-neighbors, and report the most favorable subset across all configurations.

| Choices admitted | Configurations |
|---|---:|
| Starting point in the cycle | 12 |
| Direction around the cycle | 2 |
| Direction of writing inside all captions | 2 |
| Ordinary or grouped EVA units, including grouped benches such as `ch` | 2 |
| ZL or IT transcription | 2 |
| Published order or an additional column-first sensitivity check | 2 |

Each edition was tested on the same ink. All spaces inside each complete caption were joined. Both possible written orders were applied consistently across captions. The extra column-first reading gives the hypothesis more freedom than the Hebrew appendix warrants. The upper bound stays at one with or without it. The complete score of twelve is recovered from an artificial encrypted and rotated copy of the source names. To replay offline from the repository root, run `python interpretation/sefer-ha-razim/month-names/check.py --output /tmp/razim-names.csv` and compare with the deposited [results](results.csv). [Code](check.py)

This comparison rules out the proposed literal register in Morgan’s edited spelling under these two segmentation conventions and this class of cipher. A different register, historical spellings, translations, abbreviations or a different encoding need their own independently motivated test. The positions and spellings here received no validated translations.

A later manuscript preserves variant spellings and a common ending at five specified positions. Four of those positions agree in the Voynich, a result readily attained by other sets of positions on the same wheel. [Witness variation and all comparison sets](variant-note.md)
