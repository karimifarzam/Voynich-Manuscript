# When a cipher depends on where the words begin

Johannes Trithemius composed his *Steganographia* around 1499–1500. It was first printed in 1606. Book I gives an invocation beginning with the six words below. Following the extraction demonstrated by Jim Reeds, take letters 2, 4, 6 and so on of words 2, 4, 6 and so on. The spelling recovered is **PRYMUS APEX**, normalized in Reeds as *primus apex*. This instruction belongs to an actual enciphered passage. It is later than the Voynich parchment date of 1404–1438. [Reeds, pp. 292–294](https://doi.org/10.1080/0161-119891886948) · [First printed edition, Freiburg copy](https://dl.ub.uni-freiburg.de/diglit/trithemius1606)

| 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| padiel | aporsy | mesarpon | omeuas | peludyn | malpreaxo |
| | **pry** | | **mus** | | **apex** |

Book III offers a second mechanism. What look like astronomical tables under planetary or zodiac headings conceal messages in numbers. Reeds and Thomas Ernst independently found readable material. A repeated Latin pangram about Carthage and German plaintext gave checks extending beyond a single lucky word. The Book I extraction tested below is distinct from the numerical encoding of Book III. [Reeds, pp. 305–312](https://doi.org/10.1080/0161-119891886948) · [Ernst’s account](https://doi.org/10.1080/0161-119891886957)

## Applying the documented extraction to Voynich editions

We asked whether a reader could at least agree on **which signs to extract** before assigning a language to them. We compared the two pinned transcriptions at the same prose-line addresses. A line qualified when both editions supplied plain signs in the same order, with at least six grouped EVA units and without transcriber-marked breaks for drawings. In each trial we began the extraction again at the start of the line. Those choices let us isolate editorial differences in where words begin while giving both readings the same starting point. A historical user might instead have begun at a paragraph or other marker. The calculation measures sensitivity to word boundaries. It does not score any putative hidden language. [Design recorded before scoring](design.md)

| Zandbergen–Landini treatment compared with Takahashi | Starting word | Lines with identical sign streams | Lines whose word divisions differed | Lines with different extracted positions | Lines with different extracted EVA sequences |
|---|---:|---:|---:|---:|---:|
| Split doubtful gaps | 2, historical rule | 1,791 | 485 | 465 | 462 |
| Split doubtful gaps | 1, sensitivity | 1,791 | 485 | 474 | 473 |
| Join doubtful gaps | 2, historical rule | 1,791 | 656 | 643 | 640 |
| Join doubtful gaps | 1, sensitivity | 1,791 | 656 | 647 | 645 |

With doubtful gaps split, the extraction yields a different sign sequence on **462 of the 485 lines where the two editions disagree about word boundaries (95.3%)**, or **462 of all 1,791 eligible lines (25.8%)**. On f1r.8 the editors agree on the order of signs. ZL separates `os chy` where IT gives `oschy`. The extracted sequence changes from `o y t o s a n o` to `o y t o s y o`, with both editions starting at the second word. A space-dependent proposal must specify which mark fixes the initial phase and why an uncertain gap switches the counting. Facsimile evidence can then decide between conflicting extractions. These results tell us nothing directly about ciphers that ignore spaces. [Every affected address, spelling and sign position](changed-boundaries.csv) · [Yale f1r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006076)

The test first recovers the known six-word Trithemius example and checks a deliberate change in spacing on a synthetic sample. To regenerate the tables offline, run `python interpretation/astromagia-ciphers/spacing/check.py --output build/cipher-spacing`. The repository reader checks the source-transcription hashes. [Source](check.py) · [Summary](summary.csv) · [Independent reader studies on Voynich gaps](../../../research/SPACING.md)
