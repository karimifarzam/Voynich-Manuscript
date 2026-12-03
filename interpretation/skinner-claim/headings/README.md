# Can an illustrated plant name lead the reader to an entry?

**In BnF Hébreu 1199 five consecutive plant names recur as prose headings, in reverse order relative to the illustrated leaves.** That is a stronger comparison for Skinner’s proposed medical milieu than the impression that a leaf resembles hemp. It gives a procedure whose result another reader can check. The evidence for the five correspondences below is Laurent Héricher’s catalogue of the manuscript, which lists the illustrated leaves in transcription and quotes the separate Hebrew prose page. The comparison is at the level of identified names, allowing for catalogue transliteration. [BnF catalogue, especially ff28r–30r and 68r](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r) · [Digitized manuscript](https://gallica.bnf.fr/ark:/12148/btv1b10545274f)

| Illustrated entry in the BnF catalogue | Prose heading at f68r, in its reading order |
|---|---|
| f30r · canlaritas romana | 1 · קנלריטאס רומנא |
| f29v · rena | 2 · רינא |
| f29r · teriaco | 3 · טריאקו |
| f28v · bususiles | 4 · בוסוסיליס |
| f28r · angales | 5 · אנגליס |

The sixth heading is סירפינטינא, while f27v is catalogued as *tores*. The five-name run is a local correspondence. The historical procedure we inferred from it was tested on the Voynich with the two orders allowed from the outset. This historical example was chosen after seeing the BnF record. It says nothing about how common the practice was across herbals.

**What identifies the Jewish adaptation?** Sivan Gottlieb compares a northern Italian Hebrew translation with Latin alchemical herbals and finds editorial changes. Plant names could pass between Latin, Italian and Hebrew writing. In particular, Hébreu 1199 contains a collecting instruction naming the *Shema* (ובקריאת שמע) on f67v, in the entry headed טורוגס. An instruction one can actually read establishes a Jewish religious practice in this text. It also shows why Jewish use and botanical terminology of Latin or Italian origin can coexist. The BnF catalogue dates the manuscript to about 1500, and Gottlieb to the end of the fifteenth century. A 2020 BnF blog post gives the end of the sixteenth century. The catalogue and the specialist study supply the chronology used here. All three datings place the surviving object later than the Voynich parchment interval. [Gottlieb, “Already Verified,” 2023](https://doi.org/10.1017/9781009389792.007) · [BnF Hebrew transcription](https://archivesetmanuscrits.bnf.fr/ark:/12148/cc8082r) · [Héricher’s 2020 illustrated discussion](https://manuscripta.hypotheses.org/3066)

## Voynich result

Use the 194 positions marked as plant-fragment labels (Lf) on pharmaceutical panels. Compare those complete captions with the opening words at explicitly marked paragraph starts on the pharmaceutical panels and in the final star-paragraph quire. A label of two words has to match two consecutive opening words. Labels and entries must retain their order within their respective panels. We test either order of the labels, preserve ineligible slots, and never assume a plant identity, a language or a value for a glyph. The program first checks that the five BnF name identities, already reconciled by a reader, reproduce the stated order. This checks the sequence search. The software does not independently decipher Hebrew. [Design recorded before counting](protocol.md) · [Historical input](paris.csv) · [Both editions and eligibility](counts.csv)

| Transcription | Eligible labels | Pharmaceutical entry starts | Exact label/start pairs | Star-quire entry starts | Exact label/start pairs |
|---|---:|---:|---:|---:|---:|
| Zandbergen–Landini, doubtful spaces split | 175 | 44 | 0 | 285 | 0 |
| Zandbergen–Landini, doubtful spaces joined | 175 | 44 | 0 | 285 | 0 |
| Takahashi | 187 | 46 | 1 | 285 | 0 |

The one match, EVA *oteol* at f100r.20 and f99v.37, has no matching neighbour. Neither edition yielded a two-name run. The 285 star-paragraph starts are **candidate heading positions**. Whether a star marks a recipe or whether its first word is a title remains unknown. Distinct forms at the beginnings of Voynich paragraphs could themselves suppress exact matches. Titles later in an entry, attached grammatical endings, spelling shifts, free word order, a different section arrangement and a cipher that changes spellings all fall outside the test. This result weakens a specific literal indexing mechanism. It does not identify a religion or rule out a medical use. [Sole hit](matches.csv) · [Earlier test of visually paired plant fragments](../../../text-analysis/cribs/METHODS.md)

Run `python scripts/reproduce.py herbal-headings` from the root. The script uses the two hash-verified IVTFF sources and writes the two result tables in scratch space. [Program](check.py)
