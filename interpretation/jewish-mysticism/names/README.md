# Do the diagram labels preserve the order of the 72 Names?

**The longest match in the primary reading spans three adjacent captions. All 999 shuffled name orders produced a match at least that long.** A four-caption match appears in the other transcription, in the inner Sagittarius ring. It fails on the next caption and depends on two disputed readings. None of the six transcription and sign-parsing choices reaches five names, even with one missing or damaged label allowed. [Permutation results](summary.csv) · [Manuscript addresses and projected spellings](examples.csv)

## What the Hebrew text predicts

In *Ḥayyei ha-ʿOlam ha-Ba*, Abraham Abulafia describes an operation on Exodus 14:19–21. Write the first verse's 72 consonants in reading order, the second verse's 72 in reverse and the third verse's 72 forward. Read each column downwards. The beginning is **והו**, **ילי**, **סיט**. A name can have the same letter twice, and a letter from one name can reappear in a specific position several names later. A one-to-one substitution preserves all these relationships. This makes a chain of adjacent names more discriminating than an isolated three-sign match. [Abulafia's text](https://aboulafia-writings.com/en/books/hayei-haolam-haba) · [Hebrew verses](https://www.sefaria.org/Exodus.14.19-21) · [All 72 names in derived order](names.csv)

The test covers 352 positions. The 28 zodiac figure bands and top rows on twelve panels contain 298 inscribed figure labels and one explicitly unlabeled Gemini figure. The two star fields, f68r1 and f68r2, contribute 29 and 24 labeled sites. We tried both directions within each field or band and both directions for reading its written triplets. An alignment uses one consistent substitution and one placement throughout: an entire three-sign label, the first three signs of the first word, or the last three of the last word. There is no wrap from the end of a band to its beginning. A run is a local hypothesis; different runs can have different keys. [Every register and its coverage by placement](coverage.csv) · [Diagram and label order](../../sefer-ha-razim/text/README.md) · [Star-field photographs and descriptions](https://www.voynich.nu/q09/index.html#f68r1)

Under the primary ZL grouped reading, only 12 inscriptions qualify as complete three-sign labels. Prefixes are readable at 319 sites and suffixes at 312. Thus the high-coverage result concerns names embedded at a consistent edge. The largest run of *complete* readable three-sign names is one in each domain under ZL, and two in the zodiac under IT. Each count uses observed sites only. A gap in the sensitivity analysis contributes zero matched names and must lie inside a run. [Results for each domain and placement](strata.csv)

| Reading | Maximum, intact sequence | Shuffled orders attaining it or better, out of 999 | Maximum, one gap permitted | Shuffles attaining it or better |
|---|---:|---:|---:|---:|
| ZL split, grouped EVA | 3 | 999 | 3 | 999 |
| IT split, grouped EVA | 4 | 297 | 4 | 301 |
| ZL joined, grouped EVA | 3 | 999 | 3 | 999 |
| ZL split, constituent EVA | 3 | 999 | 3 | 999 |
| IT split, constituent EVA | 4 | 267 | 4 | 271 |
| ZL joined, constituent EVA | 3 | 999 | 3 | 999 |

The shuffle moves the 72 **whole Hebrew names**. It preserves each name's internal letter pattern, the global alphabet frequencies and the Voynich labels, while changing which names are consecutive. Each shuffled search gets the same opportunities to select a starting name, register, caption, traversal, internal direction and placement. In the primary intact comparison, 819 shuffles reached three and 180 reached four. For the IT grouped intact comparison the upper-tail randomization p is .298, including the usual one-draw correction. [Full null histograms](summary.csv)

## Why the four-label example stops

The sole four-name fit in intact grouped IT aligns Hebrew names 33–36 with **f73v.27 → f73v.24**. Take the last three signs of each word and reverse them. The rows use normalized medial Hebrew letters throughout. [Sagittarius photograph and description](https://www.voynich.nu/q12/index.html#f73v) · [IT transcription](../../../inputs/transcriptions/IT2a-n.txt) · [ZL transcription](../../../inputs/transcriptions/ZL3b-n.txt)

| Name | Hebrew | IT locus and full reading | Three signs, in trial order |
|---|---|---|---|
| 33 | יחו | f73v.27 `okal` | l · a · k |
| 34 | להח | f73v.26 `oiair` | r · i · a |
| 35 | כוק | f73v.25 `oky` | y · k · o |
| 36 | מנד | f73v.24 `ched` | d · e · ch |
| 37 | אני | f73v.23 `otedy` | y · d · e |

By the fifth caption, the previous four have already assigned **נ → e** and **י → l**. Name 37 therefore requires a triplet ending **e · l**. The next caption gives **d · e** in those positions. ZL also marks f73v.26 as `oia?` and reads f73v.24 as `eeed`. These are two editions of the same ink. This example yields neither a transferable letter key nor a reading of the figures.

The study tests one sequence on particular diagram registers. It cannot decide whether the figures are spirits, whether a different list is present, whether the text has a Jewish source, or whether an author borrowed a method without copying its names. The zodiac order comes from the documented bands. For the two-dimensional star fields, IVTFF gives an editorial sequence and the original traversal remains uncertain. Whole-word eligibility is especially sparse, and a variable sign system, variable name placement, different grouping or more missing entries would change the question.

## Reproduce

From the repository root, run `python interpretation/jewish-mysticism/names/scan.py --output /tmp/voynich-72-names`. This uses the standard library, the pinned IVTFF sources and the existing zodiac band inventory. The default is 999 shuffled name orders with seed 2026120172. Synthetic encodings of seven actual names are recovered as full labels and both kinds of embedded names. A fixture with a missing central name recovers six observed names, compared with three for the intact-only search. An inconsistent substitution across two individually compatible names fails. [Prespecified design](protocol.md) · [Script](scan.py) · [Control results](fixtures.csv)

The local Hebrew input contains only the consonants of the three Masoretic verses. We checked all 216 characters independently against Open Scriptures' pinned Westminster Leningrad Codex XML and found exact agreement with Sefaria's *Miqra according to the Masorah* text (Hebrew edition license CC BY-SA). The only normalization after that check is to unify the five Hebrew final-letter shapes with their ordinary letters when forming names. The input file's SHA-256 is `81d298da1a1afb1a9a6ab123c6777b1676027d955434106836cbbed0950889bb`. [Verses used](verses.csv) · [Miqra text via Sefaria](https://www.sefaria.org/api/texts/Exodus.14.19-21?context=0) · [Pinned Open Scriptures Hebrew source](https://github.com/openscriptures/morphhb/blob/2408955b1f3a1ea8acfdf5f51155674917e491b0/wlc/Exod.xml)
