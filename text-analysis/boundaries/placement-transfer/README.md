# Where did the training-selected spelling dain occur?

The training rule picked **dain** as the complete spelling most enriched at paragraph starts among ten eligible candidates. On the held-out pages, **all 20 Takahashi occurrences at line starts introduced continuation lines**, as did all 23 in Zandbergen–Landini. The proposed placement found no paragraph opening. The comparison with other d-initial words on the same panel had no opportunities to distinguish effects. [Every held-out occurrence](placement-cases.csv) · [Counts, baseline and uncertainty](placement-test.csv)

| Held-out line starters | dain at paragraph start | dain on continuation | Other d-initial words at paragraph start | Other d-initial words on continuation |
|---|---:|---:|---:|---:|
| Takahashi | 0 | 20 | 4 | 277 |
| Zandbergen–Landini | 0 | 23 | 4 | 266 |

## One prediction fixed on the even quires

The analysis looked only at the first token of a running-text line. The transcriber's paragraph-start marker distinguishes the first line of a paragraph from a continuation. We used the even Takahashi quires to rank complete spellings. A candidate needed at least eight line-opening occurrences, four panels, two quires and three panels on which a shuffle could give it different paragraph positions. Within an individual panel the shuffle exchanges only first tokens with the same opening sign. This preserves the unusually strong positional preferences of some signs. Ten candidates met the support thresholds; four had positive scores. [Selection procedure and prior exposure to these pages](../../../research/protocols/placement-transfer.md) · [Full training ranking](placement-ranking.csv)

Among 26 even-quire line openings with dain, three opened paragraphs. The panel-and-sign null expectation was 2.061; the difference amounts to fewer than one occurrence. Both the chosen spelling and the direction of the test were fixed before scoring odd pages. The candidate was carried across to the other transcription unchanged. The two editions describe the same pages.

## Why the held-out conditional comparison lacks information

The very first test appearance occurs at **f1r.14**, transcribed in IT as `dain oiin chol odaiin chodain`. It opens a continuation line. All 20 IT cases and all 23 ZL cases receive that same classification. The four odd-quire panels with a d-initial paragraph start were f67r2, f88r, f99v and f101v in both editions. None had a line opening with dain. On the 16 IT panels and 18 ZL panels where dain did open a line, the same-initial alternatives likewise supplied zero paragraph starts. [Panel counts](placement-panels.csv)

Consequently every within-panel shuffle preserving the first sign also puts exactly zero dain tokens at paragraph starts. Its exact count interval is 0–0 and the one-sided enrichment probability is 1. The zero excess and zero-width quire-bootstrap interval in the table are forced by the absence of overlap. They cannot exclude a placement effect on pages where both choices occur. In this sample the prediction produced no hits and the source pages offer no way to separate a whole-word preference from its opening sign and panel. No English reading follows from this test.

From the repository root, `python text-analysis/boundaries/placement-transfer/compare.py --output build/placement-transfer` rebuilds the four CSVs using the local IVTFF editions and NumPy.
