# The Voynich Manuscript: a visual field guide

[Open the illustrated PDF](../visual-guide.pdf) · [Full-resolution historical plates and source notes](visual-sources/README.md) · [Scan and folio register](../scan-register.csv)

This guide brings the investigations up to and including the follow-up to revision `0a7f8f6` together in one place. All dates in the historical plates refer to the individual witness, rather than the date a text was first composed. “EVA” names symbols in a modern transcription. An EVA label supplies neither a sound nor a meaning. IT and ZL are two readings of the same surviving object. A measured gap can be a distance between printed word rectangles, blank columns in a scan, or two reader-marked stroke endpoints. The guide names the measurement each time.

## Follow the pages

| Pages | What to look for |
|---|---|
| 1–2 | A herbal page introduces the object, followed by six types of illustrated layout. Some of the 209 supplied scans show multiple panels. The section names describe images. |
| 3 | Material dating, separate from custody: the pooled measurements of four parchment leaves yield 1404–1438 (95.4%). The Prague record is much later. Marci’s letter preserves the disputed story about Rudolf II and Roger Bacon. A specific author, language and workshop remain unknown. |
| 4 | A clickable map connects the scan register, transcription, tests of proposed readings, withheld quires, return to the ink and comparison with dated art. |
| 5 | Read the original ink on f33r.2 alongside four IT word groups. The first three measured gaps are 12, 8 and 21 native pixels. Match the first word’s final EVA y to the next word’s initial q. |
| 6 | Within-page shuffling erased a measurable word-edge pattern in a modern imitation, but its exact 608-byte message still decoded. Another test predicted possible new spellings such as qoly. A simple label dictionary failed at otaldy. |
| 7 | Photographs and group medians show where a new test recovered small ink gaps lost when readers had to agree on a division into words. |
| 8 | The new shape test checks whether a pair of signs predicts spacing better than the separate signs. A second test tries to predict a specific paragraph-opening word. Both preserve failed examples. |
| 9–11 | Compare the violet, the Italian bath, and calendar figures with actual folios. Each plate points out a mismatch that limits the inference. |
| 12 | A double loop is a numeral in one original manuscript, and a related form is a cipher alternative in another. The printed depiction of the cipher form dates to 1902; a linked photograph shows the 1401 hand. |
| 13 | Inspect the stars and divided centre on f68v3. A schematic identifies the three zones; the link opens the BnF’s photograph of Français 565, f23r. Its opening folio, 1r, actually depicts a writer beside an armillary sphere. |
| 14 | A progress ledger, a linked plate index and the next collection rule. |

## What changed in this round

**We can measure many disputed positions.** On six single lines from six leaves spanning four attributed hands, the editions agreed on the glyph sequence. We registered 59 sites, excluded a drawing interruption, and showed 58 masked crops to two separate AI visual readers. They shared a nominated location on each crop; neither was asked “one word or two?” Both supplied usable endpoints at 49 sites. Of 14 disputes, 12 could be measured. Their median was 0.259 of the local line pitch, against 0.549 for 31 agreed ordinary gaps and 0.118 for six intraword controls. Five of the measured disputed sites were at most a quarter pitch. Every measured dispute was narrower than its nearest agreed ordinary space on the same line, but no control shared both edge shapes. Readers could not jointly resolve nine crops. The ordinary and disputed width ranges overlap. One of these sites was independently measured in Gheuens’s human survey. [Methods and original RGB crops](../boundaries/stroke-endpoints/README.md) · [Per-site data](../boundaries/stroke-endpoints/endpoints.csv)

**Pair-specific spelling cues add little precision in the new test.** Pairs of nonoverlapping junctions on one line shared an ending or opening. Training used even quires and testing used odd quires. Adding a term for the specific combination reduced root mean squared error by approximately 0.05 rectangle pixels across 1,705 IT and 1,430 ZL lines. Seven of nine quires improved in each edition. Both quire-bootstrap intervals for the squared-error gain included zero. The gain exceeded all 199 residual-shuffle controls in each edition, and the synthetic positive control detected a planted interaction. Variation among actual gatherings limits the inference. [Model, controls and named manuscript example](../boundaries/shape-transfer/README.md)

**A concrete prediction for dain failed.** On even-quire IT data the frozen rule selected dain as a possible paragraph opener. On held-out pages all 20 IT and all 23 ZL line-initial examples began continuation lines. Other words starting with d did open paragraphs, but none did so on a panel containing a line-initial dain. That left no informative panel for the more demanding same-opening comparison. This was an internal prospective choice of rule and spelling for this test on previously studied texts. [Records, ranking and first held-out occurrence](../boundaries/placement-transfer/README.md)

**Five families of external comparison now have folio-level evidence.** They establish historically available visual conventions with independently known names in the comparison works. The BnF record corrects a previously cited folio number, the St. Gallen page confirms its Sagittarius rubric, and the Roman bath reveals a mismatch between a picture and its facing text even in a readable manuscript. [Comparative source register](visual-sources/README.md)

## The next handoff

1. **Measure intervals with the same glyphs on both sides.** Before inspecting widths, inventory candidate disputed and agreed cuts across more leaves, then match the exact flanking pair within scribe and comparable line position. Record how many candidates allow a match. Retain touch, uncertain and unlocatable outcomes. Use independent full-line localization and, where possible, a human reader. The present study supplies all six line IDs, all 58 crops and the two marked endpoint files.
2. **Test a writing rule with opportunities for it to fail.** Keep word choice, training material and prediction fixed, but verify that the future test population contains both paragraph and continuation starts with the matched initial glyph on the same panels before scoring. The dain study shows what happens when those opportunities are absent.
3. **Weigh a motif against other period examples.** Assemble a comparison set chosen by region, date and genre before classifying motif features. A date and a shared motif establish plausibility. To support direct transmission, test a rarer combination on additional folios and look for an independent historical link.

From the project root, install the dependencies listed in the reproduction guide and run:

```sh
python scripts/reproduce.py stroke-endpoints
python scripts/reproduce.py shape-transfer
python scripts/reproduce.py placement-transfer
python publication/visual_guide.py
```
 [Reproduction guide](REPRODUCING.md) · [Previous studies](STUDY-HISTORY.md) · [Current handoff](HANDOFF.md)
