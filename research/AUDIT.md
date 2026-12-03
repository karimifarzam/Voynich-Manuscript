# Audit of the investigation

This reviews the repository as it stood on **30 November 2026** and records what was changed on 1 December. It was written after replaying every analysis, checking every cited source against a retrieved page, and reading the 2026 literature the earlier survey had missed.

**Summary.** The method is sound and the code reproduces. The weakness was scope. The work treated the text as a list of words and looked for meanings in labels and repeated phrases, while the strongest structure in the manuscript lies in how words are fitted to the page. Its headline result was a known effect presented as new. The survey contained about fifteen factual slips and missed the most relevant 2026 paper.

## How it was checked

| Check | Outcome |
|---|---|
| Full replay on Python 3.13 and NumPy 2.5 (the repository pins 3.12 and 2.3) | All 69 original tables reproduce cell for cell |
| The 63 catalogued sources | Every 2026 item and every source behind a checked claim was retrieved and says what the survey attributes to it. None is fabricated. A few stable catalogue pages were not reopened |
| Claims in the three reports | Checked in four passes against retrieved pages. Corrections are listed in the [knowledge base](KNOWLEDGE-BASE.md) |
| The PDF build | Regenerates the three reports with identical text from the tracked sources |
| Independent re-implementation | A new reader gives the same token counts (39,026 and 37,608), and a re-coded label lookup gives the same 13 of 164 |

## Working

- **Prediction as the standard.** Every proposed reading is tested on material held out of fitting, against a shuffled or planted control. The zodiac-name search, the day-number test, the ring comparison and the label lookups each include a positive control showing the method can detect the effect it fails to find. This guards against the commonest failure in the field, a reading built on one resemblance.
- **Restraint.** No word is claimed to be read. EVA is treated as a notation for shapes. The two editions are kept apart and described as two readings of one object.
- **Reproducibility.** Inputs are hashed, seeds are fixed, and one command replays everything.
- **The matched `q` comparison.** Comparing `qokeedy` with `okeedy` on the same panel and line position was the right design. Independent 2026 work reaches the same result, and the boundary study extends it.
- **The source list.** Dated, typed and accurate.

## Needs work

1. **Layout was ignored.** The earlier reader discards the kind of separator, the position in the line and the drawing gaps. Three 2026 preprints locate the manuscript's structure exactly there. A new reader keeps this information, and the [boundary study](../text-analysis/boundaries/README.md) uses it. Earlier analyses still run on the old reader.
2. **A known effect was framed as a discovery.** The link between a final `y` and a following `q` goes back to Currier (1976) and Smith and Ponzi (2019). The README and reports now say so.
3. **The ending study has no independent grammatical identification.** The tested endings predict the next word inside a line (0.023 excess bits). The estimate across a line break is −0.001. This difference is consistent with a line-sensitive writing convention, a linguistic pattern aligned with lineation, or a generative process. The original study did not compare a fitted copying generator.
4. **The herbal against pharmaceutical classifier is confounded.** Its 86% balanced accuracy within one hand may reflect a documented difference in spelling habit: `eo` occurs in 24.7% of pharmaceutical words and 4.9% of early herbal ones. It does not show topical vocabulary. A fair test would classify on forms with those habits removed.
5. **Tests on a handful of drawings cannot decide anything.** The masked-rater study has five caption occurrences and two AI raters looking at the same scans. The f66r column tests rest on pixel positions marked by hand for 13 to 22 pairs. They are recorded nulls and should be read as such.
6. **Many tests, no overall accounting.** About two dozen analyses were designed after looking at the data. Most say so. None corrects for the number of questions asked. Treat any single p value near 0.05 as a lead.
7. **Counting conventions were unstated.** The total of 39,026 words counts every doubtful space as a break. The same file has 36,278 words otherwise. Type and hapax figures move with that choice.
8. **Three readers.** `text-analysis/corpus/analyze.py`, several script-local parsers and `text-analysis/boundaries/ivtff.py` parse the same files. They agree on counts. They should become one.
9. **The Latin transfer test has a narrow scope.** If `qo` always represents Latin `qua` and Voynich spaces preserve ordinary word boundaries, the observed rate of `qo` openings exceeds the rate of `qua`-initial words in each of the two Latin controls. Different Latin sources, segmentation or encoding rules could change the outcome. The layout correlations alone cannot establish or exclude a fixed reading.
10. **The Quire 20 gallows count is accurate and not new.** Published word templates already forbid `ch` after a benched gallows. The wording now says this.
11. **Verbatim label lookups were re-run.** Labels drop the initial `q`, so verbatim matching could have hidden real matches. Ignoring `q` leaves the result null (16 found, 15.25 expected). [Table](../text-analysis/boundaries/labels-without-q.csv)

## Removed

| Removed | Reason |
|---|---|
| `READ-ME.txt` | An older handout note duplicating the README, with stale statements: that the editions must be downloaded, that there are 63 sources, that the report has no boundary results |
| Handoff item 3, new raters for the `otoky` and `otaly` captions | Each caption occurs twice. No design with two or three occurrences can separate a shared meaning from chance |
| "The strongest physical case" credited to the July 2026 paper | The f78v/f81r join was noticed decades earlier |
| The 21 April date, the 600 florins in imperial accounts, the disputed year of Marci's letter, the "dated wheel", the "affixes" in Hauer and Kondrak, the "p. 18" incipit | Wrong or unverifiable. See the corrections table |
| Stale replay instructions in the two `START-HERE.txt` files | They described a zip handout and a download step that no longer apply |

Nothing else was deleted. The four folders that test whether a label recurs in nearby text (`cribs`, the corpus label test, `text-analysis/patterns/plant`, `text-analysis/decipherment/objects`) overlap, but each feeds a table in the replay and a passage in the reports. Merging them is a restructuring task, listed in the [handoff](HANDOFF.md).

## Added on 1 December 2026

- A [knowledge base](KNOWLEDGE-BASE.md) of nearly 600 sourced claims in five sections.
- The [boundary study](../text-analysis/boundaries/README.md): five analyses, 22 tables, a four-page [report](../publications/pdf/boundary-study.pdf).
- [Word rectangles](../inputs/geometry/NOTICE.md) from the voynichese.com project, under the Apache License 2.0.
- Twelve sources in the [catalogue](source-guide.csv), now 75 records.
- Corrections to the survey, the paired readings and the decipherment study, rebuilt from their sources.

## Follow-up on the classifier and the boundary mechanism

The [eo ablation and quire O check](../text-analysis/corpus/section-spelling.md) now measure the concern in item 4. Zandbergen’s published 24.66% applied to a pooled group that included late herbal material. The [new comparison](MECHANISMS.md) also tests an explicit copying model, a layout-conditioned generator and a separate publicly decodable book. The earlier statements about all published generators must be read in light of the v21 fixture.

## Tests following the writing-mechanism study

The new work checks rectangle gaps against a published human survey and against full-line readings on fresh odd-quire folios. It distinguishes the frequency of a chosen pair from its odds ratio, tests a training-only adjustment to the generator and intervenes on the modern book's word order before decoding. The reader survey crosswalk and same-line comparisons were independently reimplemented to verify the locations and results. [Findings and limits](SPACING.md) · [Decoding interventions](../text-analysis/boundaries/message-controls/README.md)

## Field guide verification

For the latest handoff, two readers scored 58 nominated stroke intervals without being asked whether the marks formed separate words. The independent positional tests also retained their negative and non-informative results. Image leads discovered through Exa were checked against original or institutional reproductions, separately from the date and provenance records. The guide corrects the folio of the Paris miniature and identifies the exact St. Gallen page and its rubric. The two readable manuscripts give the double-loop sign different roles. [Evidence and test results](VISUAL-GUIDE.md) · [Source register](visual-sources/README.md)

## Word atlas and identifications tested on new material

The [two-edition concordance](../text-analysis/lexicon/INDEX.md) preserves literal addresses and separates editorial choices. Its clean frequencies, order and page totals reconcile to the recorded occurrence slots. The [vector query](../text-analysis/lexicon/VECTORS.md) exposes the contribution of each feature to a similarity score. An independently coded check recovered the direction scores and the masked-Latin ranks. All exact-frequency ties at the cutoff in Peter of Eboli’s corpus leave the success criterion unmet. The study fixed that criterion internally before scoring.

The [word-order test](../text-analysis/lexicon/order/README.md) is limited to recurrent pairs with training support. It covers 5.6% and 4.5% of otherwise eligible internal sites in the held-out readings. The [planetary predictions](../text-analysis/lexicon/anchors/README.md) and [herbal image predictions](../text-analysis/lexicon/transfer/README.md) failed on held-out material and recovered planted signals. The [Latin word-role test](../text-analysis/lexicon/role/README.md) recovered four exact identities within one author and none in the top five across authors. These checks permit a claim about ordering, while leaving the words’ meanings open.
