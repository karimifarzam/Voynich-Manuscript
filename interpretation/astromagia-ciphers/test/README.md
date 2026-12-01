# Fontana's encrypted fountain prose and the Voynich word edges

Giovanni Fontana's fountain on f22v offers a comparison from the likely period of the Voynich parchment. The identifiable fountain has a caption in ordinary Latin above a second passage in cipher. In that second passage Heinrich Schulte reads the writer naming himself and discussing fountains he devised. On f26v the passage is entirely in cipher. On f27r a plain-script heading precedes another cipher passage. These three illustrated hydraulic passages give us actual historical cipher prose with a recoverable plaintext. [Munich Cod.icon. 242, Venice, c. 1420–1430](https://codicon.digitale-sammlungen.de/inventiconCod.icon.%20242.html) · [Schulte, Munich Cod.icon. 242 a, 1910](https://mdz-nbn-resolving.de/urn:nbn:de:bvb:12-bsb00015141-6)

**The beginnings and endings of Voynich words separate much more strongly in this comparison.** Take two different word positions. How often do their two beginnings or their two endings match? How often does the beginning of one match the ending of the other? Fontana's 87 eligible words give 8.77% for like edges and 4.50% for crossed edges, a difference of **4.26 percentage points**. A one-to-one change of alphabet leaves every equality intact. The matched Voynich bathing passages typically give differences of **22.80–23.34 points**, depending on the transcription. [Actual Fontana words and edges](fontana-words.csv) · [Full numerical results](matched-results.csv)

| Text and representation | Eligible words per draw | Edge difference, percentage points | Middle 95% of matched draws |
|---|---:|---:|---:|
| Fontana hydraulic cipher, recovered Latin | 87 | 4.26 | Single historical sample |
| Voynich bathing prose, IT grouped EVA | 87 | 22.80 median | 17.98–28.64 |
| Voynich bathing prose, ZL grouped EVA | 87 | 23.34 median | 18.60–29.30 |
| Voynich botanical prose, IT grouped EVA | 87 | 13.99 median | 9.84–18.99 |
| Voynich botanical prose, ZL grouped EVA | 87 | 14.29 median | 9.93–19.57 |

In all 4,999 draws for each of these Voynich comparisons the score exceeded Fontana's. Taking EVA constituent letters separately also left the gap open. The bathing medians were 20.18 and 20.70 points, and the botanical medians were 14.25 and 14.37. Texts from different plants or diagrams can differ in topic and vocabulary. Matching lengths alone cannot remove these differences. This sample makes a one-to-one replacement of letters in **writing like these three Latin descriptions** a poor fit under either tested Voynich sign parsing. Another language, a different Latin register, abbreviations, variable spelling, homophones, position-specific signs, or different word divisions remain possible. [Alternative sign parsing and section results](matched-results.csv)

## Check the passages

| Fontana folio | Writing counted | Manuscript and decipherment |
|---|---|---|
| f22v | 25 eligible words. The cipher starts below an ordinary Latin caption. The two fountain words on the first cipher line share the same opening sign sequence. The partly abbreviated or diagram-letter-filled tail after Schulte's *que sunt* is outside the sample. | [Original](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00013084_00049/full/1550,/0/default.jpg) · [Schulte p. 17, upper passage](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00015141_00039/full/1900,/0/default.jpg) |
| f26v | 23 eligible words from the cipher block beside the water apparatus. | [Original](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00013084_00057/full/1550,/0/default.jpg) · [Schulte p. 19, middle passage](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00015141_00043/full/1900,/0/default.jpg) |
| f27r | 39 eligible words. The original shows the first line in ordinary script. The cipher follows it and corresponds to the passage beginning *canalis* in Schulte. | [Original](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00013084_00058/full/1550,/0/default.jpg) · [Schulte p. 19, lower passage](https://api.digitale-sammlungen.de/iiif/image/v2/bsb00015141_00043/full/1900,/0/default.jpg) |

The original images establish where the script changes. For the quantitative count we transcribed Schulte's handwritten **decipherment** and marked uncertain readings in brackets before computing the scores. The entered spellings are documented and require no OCR. We did not classify every individual medieval ink shape by hand. Schulte's expanded or normalized spelling and segmentation could differ from Fontana's individual cipher marks. The invariance is exact for an ideal one-sign-per-letter recoding that preserves the entered words. [Entered text and excluded readings](fontana.csv) · [BSB decipherment and image license](https://api.digitale-sammlungen.de/iiif/presentation/v2/bsb00015141/manifest)

## Sampling and checks

The Latin comparison merges u/v and i/j and retains words of 3–7 letters. The 87 words include 23 of length three, 17 of length four, 21 of length five, 15 of length six and 11 of length seven. Each Voynich draw matches **each passage's** distribution exactly. It takes positions without replacement from three distinct physical leaves in the same section. All ten biological leaves could supply each individual passage, giving 720 ordered triples. We use only clean paragraph tokens from the two pinned IVTFF editions. Grouped EVA recognizes `ch`, `sh` and the four conventional bench-gallows combinations as one sign each. The range describes variation across draws from this manuscript. IT and ZL are two readings of the same ink, and 4,999 draws reuse material. [Protocol specified before scoring](protocol.md)

An arbitrary bijective renaming reproduces the historical score exactly. Independently reversing each Latin word with probability one half produces a middle 95% range of −0.63 to +1.00 points. None of 4,999 such mixtures matches the actual Latin edge separation (one-sided randomization p = .0002). Fontana's three individual passages score 5.83, 7.51 and 4.72 points. Pooling can give a lower value when the identities of favored edge letters change by passage. [Fontana control results](fontana-results.csv)

Run `python interpretation/astromagia-ciphers/test/compare.py` from the repository root. It uses the Python standard library and verifies the pinned IVTFF checksums. The manual Fontana input has SHA-256 `f584732a904f728fe83266fe83d10debcb14c0d8e2734f6b0206a4ac423b8e8c`. [Script](compare.py)
