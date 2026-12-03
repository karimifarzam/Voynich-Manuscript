# Where else do Hannig’s proposed words appear?

Hannig prints a Voynich 101 transliteration by Glen Claston and then his own edited version of f1r.1. One small editorial choice matters. Claston records the second group as `9,hae`, with a doubtful division. Hannig joins it as `9hae` and reads “farmer”. Both EVA editions in this project read one group, `ykal`. This gives a reason to join the glyphs. Their boundaries alone cannot identify the noun. [Hannig, printed p. 3 (PDF p. 4)](https://sf8d8ce4c78159e23.jimcontent.com/download/version/1591559575/module/15835537224/name/Voynich_Hebr%C3%A4isch_von_Rainer%20Hannig_7_6_20.pdf#page=4) · [Claston transcription, GC2a](https://www.voynich.nu/data/GC2a-n.txt)

| Candidate on f1r | Claston form in Hannig | Exact Claston occurrences, doubtful spaces joined | EVA form on f1r | Takahashi | Zandbergen–Landini, doubtful spaces split |
|---|---|---:|---|---:|---:|
| “groaned” | `fa19s` | 1 | `fachys` | 1 | 1 |
| “farmer” | `9hae` | 12 | `ykal` | 16 | 11 |
| “times” | `Akam` | 3 | `ataiin` | 1 | 1 |
| Abolays or Abulafia? | `98ayai29` | 1 | `ydaraishy` | 1 | 1 |
| Maimonides? | `81am` | 4 | `dchaiin` | 5 | 5 |

**Two fresh tests for “times”.** On f43r.8, IT reads `otaiin` and ZL records `[o:a]taiin`. On f112v.9 both read `otaiin`. Claston has exactly `Akam` at both places and on f1r.1. A researcher who searched clean EVA `ataiin` would miss both candidates. This is a case where preserving the proposed decipherer’s original alphabet changes what can be tested. The concordances record editorial readings of the same ink. The counts give no independent evidence that any occurrence means “times”. [Both EVA transcriptions](../../../inputs/transcriptions) · [Counts under each boundary convention](counts.csv) · [Every matched position](matches.csv)

**A first attempt on f112v.9.** The word immediately before `Akam` is `oham`. Hannig had already interpreted that exact form on f1r.4 as *ha-qam*, “the enemy” (printed p. 27). Holding both of his word choices fixed gives the adjacent glosses **“the enemy / times”**. They supply neither a complete clause nor an independently identifiable quotation. Reading additional words or choosing among historical senses would be necessary to explain the grammar. Giving the two glosses a smooth English connection would conceal that gap. On f43r.8, the flanking forms are `9hoeAy` and `oe7`. [Hannig’s “times”, PDF p. 22](https://sf8d8ce4c78159e23.jimcontent.com/download/version/1591559575/module/15835537224/name/Voynich_Hebr%C3%A4isch_von_Rainer%20Hannig_7_6_20.pdf#page=22) · [Hannig’s “enemy”, PDF p. 28](https://sf8d8ce4c78159e23.jimcontent.com/download/version/1591559575/module/15835537224/name/Voynich_Hebr%C3%A4isch_von_Rainer%20Hannig_7_6_20.pdf#page=28) · [Claston, f112v.9 and f43r.8](https://www.voynich.nu/data/GC2a-n.txt)

**A possible author abbreviation in running text.** Claston also reads `81am` on f20r.11, f35r.3 and f68v2.2. Both EVA editions add a fourth occurrence of `dchaiin` on f35v.12, where Claston distinguishes the initial sign and reads `71am`. The three agreeing passages are the better places to look for a consistent name or abbreviation. Hannig suggested Maimonides from only part of the group. Even exact repetition of the full form requires an independent contextual identification. [Four proposed end credits](../first-page.md)

**How to use the two predictions.** Fix in advance the Hebrew word Hannig allows for `Akam`, the rule for choosing that reading and the grammar a plural noun must satisfy. A second reader can examine f43r.8 and f112v.9, with the opening page concealed, alongside neighboring lines from the same sections. Record unmatched glyphs, supplied letters and alternative parses before comparing translations. A matching sense and syntax for the surrounding words would be evidence beyond merely spotting the same string.

## Reproduce

From the repository root, fetch the later IVTFF edition of Claston’s transcription. The checker verifies the input hash before generating both tables. The exact bytes are revision 25 June 2025, SHA-256 `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f`. Punctuation policy is applied to each locus independently. Raw unknown signs remain in place. The EVA counts use only clean tokens from the repository’s concordance. Positions are one-based. For joined EVA rows, the position is the first underlying split slot. For GC rows it is the slot in the stated segmentation. The later GC edition is a way to look up Hannig’s printed forms, and his printed page remains the authority for his reading.

~~~sh
curl -fL https://www.voynich.nu/data/GC2a-n.txt -o /tmp/GC2a-n.txt
python interpretation/hannig/opening/check.py --gc /tmp/GC2a-n.txt --output build/hannig-opening
diff interpretation/hannig/opening/counts.csv build/hannig-opening/counts.csv
diff interpretation/hannig/opening/matches.csv build/hannig-opening/matches.csv
~~~
