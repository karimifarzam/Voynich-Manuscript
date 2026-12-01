# New data tests run on the two transcriptions (1 December 2026)

These are computations made for this report on the repository's pinned transcriptions (ZL = Zandbergen-Landini, IT = Takahashi). Code and result tables are in `interpretation/hebrew-ranking/` and `interpretation/celestial-lists/`. Every figure below is read from those tables.

## 1. Claim 1: does Hebrew stay first when the published ranking is rerun on more of the manuscript?

**Method.** A reimplementation of Hauer and Kondrak's second method from the published description (not their code). Each word is reduced to its pattern of repeated letters, a text becomes a distribution over patterns, and texts are compared by Bhattacharyya distance. Language samples: the Universal Declaration of Human Rights in 369 languages and scripts with at least 600 words (NLTK `udhr2`). Voynich text: all paragraph text, not only the 43 pages of the original study, in both transcriptions and under three ways of grouping glyphs into units (single EVA characters; benched groups such as ch and sh joined; benches and i-strokes joined).

**Result: the Hebrew ranking is robust and extends to the whole book.**

| Text | ZL, EVA characters | ZL, benches joined | ZL, benches and i-strokes joined | IT (same three) |
|---|---|---|---|---|
| Whole text (33,941 words ZL) | 2nd of 369 | 1st | 1st | 2nd, 1st, 1st |
| Currier B | 2nd | 1st | 1st | 2nd, 1st, 1st |
| Bathing section | 2nd | 1st | 1st | 1st, 1st, 1st |
| Starred paragraphs | 2nd | 1st | 1st | 2nd, 1st, 1st |
| Currier A | 1st | 4th | 13th | 2nd, 2nd, 11th |
| Herbal section | 1st | 3rd | 13th | 1st, 1st, 9th |

- Where Hebrew is second, the first place goes to Malay written in Arabic script, another script that mostly omits vowels. Arabic and Persian are usually third to fifth.
- Distances: whole text to Hebrew 0.030 to 0.034 (ZL), 0.028 to 0.034 (IT). The published figure for the 43 pages was 0.020.
- In 200 random draws of 1,500 words from the whole text, Hebrew was first in 200 of 200 draws with benches joined (both transcriptions), 194 to 200 with i-strokes joined, and 47 to 52 with single EVA characters (never below second).
- Medieval Hebrew does as well as modern: part 3 of the Kuzari in Ibn Tibbon's translation of 1167 would rank first if added under either joined convention, and third with single characters. Genesis (consonants only) would rank 2nd to 45th with joined units and 53rd to 219th with single characters.
- Method check: given the first half of each language sample, the method names the right second half first in 351 of 369 cases. It identifies the Kuzari as Hebrew (place 1) and Genesis only at place 15.
- The match is not explained by vowel omission alone. With vowels stripped from all 308 Latin-script samples and added as candidates (677 in all), Hebrew is still first or second in every case; Latin without vowels ranks 195th to 378th and Italian without vowels 378th to 487th.
- The symbol-frequency method (their method 1) puts Hebrew about 260th of 369, as in the original paper where a different language led.

**Control that limits what this means.** The same method was run on texts known not to be Hebrew:

| Text | Hebrew's rank (three glyph groupings) | Latin's rank |
|---|---|---|
| Naibbe cipher applied to Pliny's Latin (Greshko 2025), 34,764 words | 2nd, 1st, 1st | 88th, 159th, 200th |
| Self-citation generator, run 1 (no message) | 9th, 1st, 1st | 20th, 119th, 151st |
| Self-citation generator, run 2 | 2nd, 4th, 6th | |
| Self-citation generator, run 3 | 4th, 1st, 1st | |

So a cipher of Latin and a generator with no message also "look Hebrew" to this method. The ranking is a property of Voynich-style word shapes. It is a necessary condition for a letter-for-letter Hebrew text and it is met across the whole book, which is new. It cannot distinguish Hebrew from an enciphered Latin text or from generated text. One researcher's independent rough rerun (see claims1_3 notes) reached the same conclusion.

**Limits.** Word patterns are almost entirely driven by word length and letter repetition. Hebrew's lead disappears in Currier A and the herbal pages when glyph groups are joined. The language samples are short (about 1,300 words for Hebrew).

## 2. Claim 6: do ordered Jewish name lists fit the order of labels on the wheels?

**Method.** Any letter-for-letter substitution preserves which names share a first letter, which share a last letter, and which are long or short. For each wheel and each list of the same length the test tries every starting point in both directions, scores agreement on those three features, and compares with 1,000 random orders of the same list. Wheels: f67r1 (12 rays), f67r2 (12 outer labels; 12 sector labels), f67v1 (12 rim labels; 17 rays), f68v2 (12 sector texts), f69r (22 radial texts), f69v (28 radial entries), and the f57v ring of 17 single signs. Lists: Hebrew months, Hebrew zodiac signs, tribes in birth and camp order, the twelve faculties of Sefer Yetzirah, the 22 letter names, Abraham bar Hiyya's Hebrew names of the 28 lunar mansions, the 17-word childbirth list of Sefer ha-Razim; and for comparison Latin months, Latin signs, the twelve winds, the twelve apostles and the Arabic mansions.

**Result.** 100 wheel-and-list comparisons across the two transcriptions. 3 reached p <= 0.05; about 5 are expected by chance. Jewish lists: 2 of 58. Latin lists: 1 of 40.

- Best fit: the twelve rim labels of f67v1 against the Hebrew zodiac signs, p = 0.013 (ZL) and 0.017 (IT), with the alignment starting at Capricorn and running in reverse. The agreement is mostly in name length (correlation 0.66 to 0.73). It is the top result in both transcriptions but does not survive correction for 100 comparisons.
- Next: the twelve sector texts of f68v2 against the Latin months, p = 0.022 (ZL), 0.072 (IT).
- Hebrew lunar mansions on f69v: p = 0.21 (ZL), 0.22 (IT). Arabic mansions: 0.46, 0.63.
- The 22 letter names on f69r: p = 0.30, 0.52. The 22 radial texts begin with only five different signs, so they are not one-letter-per-spoke.
- The Sefer ha-Razim 17-word list against the f57v ring: p = 0.81 (ZL), 0.20 (IT); against the 17 rays of f67v1: 0.21, 0.26. An apparent hit in IT (p = 0.008) disappeared once unread signs, all written "?", were no longer counted as the same sign.
- Power: when each list was planted on a wheel under a random one-to-one substitution and a random starting point, the test detected it in 100 of 100 trials for every list.

**Meaning.** None of these lists is written on these wheels as a letter-for-letter substitution; the test would have seen it. Abbreviated names, lists not tried, or a cipher that is not one-to-one remain open. The f67v1 result is the one worth a follow-up, with a prediction fixed beforehand.

## 3. Claim 6: a count conjunction on f69r noticed during this work (own observation, not from the literature)

Folio 69r has a six-pointed star at the hub with six single signs beside its points (ZL: y, d, o, l, s and one doubtful), 22 radial texts (both transcriptions), and, counted on the facsimile scan, twelve coloured rays: eight blue in pairs on the four axes and four green on the diagonals. It also has 16 short outer units.

Sefer Yetzirah gives three of these numbers together and gives them a directional sense: the six extremities (height, depth, east, west, north, south) each sealed with letters (1:13), the 22 letters "set in a wheel" (2:4), and the twelve simple letters founded on "twelve diagonal boundaries" named by pairs of directions (5:2).

Against it: a classical twelve-wind rose also has four cardinal winds flanked by collateral winds, and 16 is the number of a later wind system, so a Latin directional diagram explains the 12 and the 16 at least as well. The research on Hebrew diagrams found no Hebrew wheel of 22 parts before 1450. The 22 texts do not begin with 22 different signs, and the letter-name order test above is negative. The count of twelve coloured rays is from one scan and has not been checked against the high-resolution Yale image.

Status: three numbers on one page match one Jewish text; no word or second feature confirms it.

## 4. Claim 4: the tekufah prediction, checked against the register

The tekufah custom (water is dangerous at the sun's entry into Aries, Cancer, Libra and Capricorn) predicts a mark on those signs. The repository's register records a crowned figure on three zodiac panels: Cancer, Leo and Libra. Capricorn is lost. So two of the three crowned panels are tekufah signs. If three of the ten surviving signs were crowned at random, two or more would fall on the three surviving tekufah signs with probability 22/120 = 0.18. The agreement is within chance, was noticed after the fact, and outside sources disagree on the number of crowns (three or four).

## 5. Which drawn counts are distinctively Jewish?

Counts recorded on the celestial pages (from the register): 4, 6, 7, 8, 9, 12, 13, 15, 16, 17, 22, 24, 28, 29, 30. Counts with a standard meaning only in Jewish sources: 13 (the rose's petals, the attributes of mercy) and 22 (the letters). Counts with no Jewish celestial list found by the research: 16 and 17. Counts shared with Latin and Arabic astronomy: 4, 7, 8, 9, 12, 24, 28, 29, 30. The research found that seven is not a Jewish count for the Pleiades (Jewish sources give about a hundred, twenty, or one star) and that 59 should not be used. Number matches alone therefore add little: two distinctive hits (13 and 22) among fifteen counts.
