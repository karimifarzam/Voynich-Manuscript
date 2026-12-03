# Do words return more often within a starred-section entry?

On f103r, both transcriptions give `shey` in lines 9 and 11, with no clean reading of that spelling in line 10. All three lines fall inside one marked paragraph. The same face also offers a counterexample. Both editions give `okey` in lines 4 and 6, absent among the clean readings in line 5, across a paragraph break. Across the surviving quire, words were about equally likely to return in either situation. [Yale image of f103r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006254) · [Every scored window](windows.csv)

## Results

The unit is a three-line window. The rates below give the chance that a randomly selected interior token from the first line matches one from the third, after excluding every spelling found anywhere among the middle line’s clean readings. Rates average first by block and then by physical leaf, so overlapping windows and densely written pages do not receive independent votes. The difference is within minus across, in **percentage points**. The 95% interval resamples leaves. The upper-tail probability compares the observed difference with 4,999 boundary shifts over the intact text. [Design fixed before scoring](design.md) · [Exact rates and shift distributions](summary.csv)

| Scope and edition | Within / across windows | Within | Across | Difference (95% leaf interval) | Shift probability |
| --- | ---: | ---: | ---: | ---: | ---: |
| Quire 20, IT | 471 / 469 | 0.647% | 0.690% | −0.043 (−0.213 to +0.120) | .683 |
| Quire 20, ZL | 445 / 463 | 0.638% | 0.679% | −0.041 (−0.213 to +0.130) | .661 |
| Other quires, IT | 754 / 217 | 0.797% | 0.944% | −0.147 (−0.472 to +0.144) | .755 |
| Other quires, ZL | 660 / 209 | 0.812% | 0.875% | −0.062 (−0.391 to +0.263) | .634 |

Quire 20 contributes 23 faces on 12 physical leaves in both editions. Six IT leaves and five ZL leaves favor within-paragraph returns. The secondary comparison has 39 IT leaves and 36 ZL leaves. Two transcriptions of a single manuscript give a check on reading and segmenting decisions. They do not double the sample. [Leaf contrasts](leaves.csv) · [Coverage and filtering](coverage.csv)

A generator using each actual block’s word frequencies and line capacities, with a one-half probability of copying a word from the preceding **generated** line, also produced small within-minus-across differences. Across 199 generated versions of the primary quire, the central 95% ranges were −0.118 to +0.082 pp (IT) and −0.107 to +0.075 pp (ZL). Both include the observed result. This comparison gives the generator the empirical vocabulary and layout. The positive control planted two alternating markers specific to each paragraph on the same layouts. It recovered +100 pp in both editions, establishing that the score responds to a strong recurring entry marker. Sensitivity to a sparse or inflected subject word could be much lower. [Generator and planted-marker results](controls.csv)

## What the comparison tests

A marked entry might name a plant, ingredient, operation or subject repeatedly. One visible consequence would be a surplus of exact spellings that disappear and return two lines later within the entry. This statistic found no such surplus. It therefore provides no preference between a reference work and the specified stationary copy process on this feature. It does not identify the generating process. Entries can use a subject word once, inflect it, or refer to it indirectly. Narrative prose can also contain paragraph-specific vocabulary. The test has no sect-specific vocabulary or ritual-language criterion.

The analysis uses adjacent, consecutively numbered P0/P1 lines within a single panel and attributed hand, excluding drawing interruptions. It keeps complete, consistently marked paragraphs and blocks with both kinds of three-line window. It uses clean transcribed tokens with doubtful spaces split, dropping the first and last original slots of the outside lines to reduce line-edge and paragraph-initial conventions. At a fixed two-line distance the across-entry population can have different line lengths and positions within paragraphs. The denominator adjusts for available pairs. Boundary shifts preserve the complete observed sequence, including copying, but do not preserve every association between line layout and paragraph position. The transcription’s paragraph marks and the number of visible stars differ on many faces. [Paragraph marks and drawn stars](../../../folios/baths-text/README.md) · [Earlier tests of copying](../../../text-analysis/boundaries/copying-notes.md)

From the repository root, run `python interpretation/ranking/test/returns.py --output /tmp/voynich-ranking` using Python 3. The shared reader verifies the included transcription checksums. The script writes the five CSVs linked above. In the window table, `within=1` means there is no marked break, and `within=0` means exactly one. Each row gives all three locus addresses, the number of available token pairs, the number of matching pairs, and every returned spelling. [Analysis script](returns.py) · [Token reader and pinned checksums](../../../text-analysis/boundaries/ivtff.py)
