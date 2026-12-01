# Do the bathing pages quote the flower or the well from the Song of Songs?

In the opening of the *Zohar*, a verse from Song 2:2 introduces the flower among thorns, **כשושנה בין החוחים**. Elsewhere the Song describes the bride's garden and calls her **באר מים חיים**, “a well of living water” (4:15). The well phrase also occurs in Genesis 26:19. We asked whether either complete Hebrew expression could appear verbatim in Voynich running prose under a consistent one-sign-per-letter substitution. [Song 2:2](https://www.sefaria.org/Song_of_Songs.2.2) · [Song 4:12–15](https://www.sefaria.org/Song_of_Songs.4.12-15) · [Genesis 26:19](https://www.sefaria.org/Genesis.26.19) · [Design specified before the search](design.md)

**Neither quotation fits any eligible three-word passage on the 19 illustrated bathing faces or on the comparison pages.** The following counts use grouped EVA signs, forward reading and split doubtful spaces. The same windows were checked against each quotation; the two rows for a given edition share a denominator. Each count concerns overlapping word groups from the same manuscript.

| Phrase | Transcription | Eligible bathing windows | Right three word lengths | Right repetitions inside all three words | One key fits the quotation |
|---|---|---:|---:|---:|---:|
| Flower among thorns | Takahashi (IT) | 5,920 | 24 | 0 | 0 |
| Flower among thorns | Zandbergen–Landini (ZL) | 5,599 | 24 | 0 | 0 |
| Well of living water | IT | 5,920 | 49 | 0 | 0 |
| Well of living water | ZL | 5,599 | 43 | 0 | 0 |

**The closest case is outside the bathing gathering.** On f111v, line 10, both editions give `cheo lol aiin` when doubtful spaces are split. Counting `ch` as one sign gives lengths 3–3–4. The repetition within each word also fits באר מים חיים. But Hebrew *yod* is the middle letter of מים and the two middle letters of חיים. The proposed key would have to read both `o` and `i` as *yod*. The same EVA `o` already represented *resh* at the end of the first word. The candidate therefore fails across word boundaries. ZL marks the gap between `lol` and `aiin` as doubtful; joining it also removes the three-word reading. This is the only candidate to clear the within-word check in any setting, and the two transcriptions describe the same ink. [Folio 111v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006267) · [All 48 configurations](results.csv) · [Exact-fit list with no data rows](hits.csv)

The search uses the ordinary and short prose types P0, P1 and Pb. It includes clean words within a line and uninterrupted joins across two consecutive lines in a marked, closed paragraph. The comparison also checks constituent EVA letters, reversed order and direction, and joined doubtful ZL spaces. It leaves open imagery inspired by the texts, translations or paraphrases, alternative writing systems, other inscriptions and lost or unreadable passages. A pictured flower or a spray of water does not require a verbatim quotation beside it.

Run `python interpretation/bridal-plants/phrases/check.py --output /tmp/voynich-bridal-phrases` from the repository root. The script checks positive and altered synthetic examples, reads the pinned transcriptions and writes both CSVs. [Source code](check.py) · [Shared window reader](../../astromagia-ciphers/formula/search.py)
