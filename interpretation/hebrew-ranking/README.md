# Does Hebrew stay first across the whole manuscript?

**Yes, and that turns out to say less than it seems.** The published word-pattern method ranks Hebrew first or second of 369 languages for the whole text, in both transcriptions. The same method also ranks Hebrew first for a known cipher of Latin and for generated text with no message. The ranking describes the shape of Voynich words. It cannot show that the words are Hebrew. [All rankings](ranking.csv) · [Control texts](controls.csv) · [Hauer and Kondrak 2016](https://aclanthology.org/Q16-1006/) · [Earlier review of the Hebrew claim](../../research/hypothesis/hebrew-and-labels.md)

## What was rerun

Hauer and Kondrak tested 43 pages. Their second method reduces every word to its pattern of repeated letters: *seems* has two letters twice and one once. A text becomes a distribution over such patterns, and two texts are compared by the Bhattacharyya distance between their distributions. The pattern survives any letter substitution and any reordering inside a word.

This folder reimplements that method from the published description. It uses the Universal Declaration of Human Rights in 369 languages and scripts with at least 600 words. It applies the method to all paragraph text, to each Currier language and to three sections. Each run is repeated for both transcriptions and for three ways of dividing the writing into units, because nobody knows where one Voynich letter ends. The authors' own Perl code is public and was not used here. [Their code](https://github.com/bmhauer/hk-langid) · [Language samples and their sources](../../inputs/languages/NOTICE.md)

## Where Hebrew ranks

| Text | Single EVA characters | Benched groups joined | Benches and i-strokes joined |
|---|---|---|---|
| Whole text | 2nd · 2nd | 1st · 1st | 1st · 1st |
| Currier B | 2nd · 2nd | 1st · 1st | 1st · 1st |
| Bathing section | 2nd · 1st | 1st · 1st | 1st · 1st |
| Starred paragraphs | 2nd · 2nd | 1st · 1st | 1st · 1st |
| Currier A | 1st · 2nd | 4th · 2nd | 13th · 11th |
| Herbal section | 1st · 1st | 3rd · 1st | 13th · 9th |

Each cell gives the Zandbergen–Landini result, then Takahashi's. These runs split words at doubtful spaces. With the doubtful spaces of the Zandbergen–Landini text joined, Hebrew is third for the whole text with single characters and still first with joined groups. Where Hebrew is second, Malay written in Arabic script is first. Arabic and Persian usually follow. These scripts leave most vowels unwritten.

- **The result is stable.** In 200 random draws of 1,500 words from the whole text, Hebrew was first every time with benched groups joined, and never lower than second with single characters. [Draws](resample.csv)
- **Medieval Hebrew does as well as modern Hebrew.** Part 3 of the *Kuzari* in Judah ibn Tibbon's translation of 1167 would take first place under either joined reading. Genesis without its vowel points would rank between 2nd and 45th across these texts with joined groups, and far lower with single characters.
- **Dropping vowels from a European language does not produce the match.** With vowels removed from 308 Latin-script samples and added as candidates, Hebrew remains first or second. Latin without vowels ranks 195th to 378th of 677. [Vowel-less candidates](vowelless-control.csv)
- **The method works on known text.** Given half of each sample, it names the other half first in 351 of 369 cases. [Checks](identification-check.csv)
- **The symbol-frequency method disagrees**, as it did in the original paper. It places Hebrew near 260th.

## Why the ranking cannot identify Hebrew

| Text known not to be Hebrew | Hebrew's rank | Latin's rank |
|---|---|---|
| Pliny's Latin under the Naibbe cipher | 2nd, 1st, 1st | 88th, 159th, 200th |
| Self-citation generator, run 1 | 9th, 1st, 1st | 20th, 119th, 151st |
| Self-citation generator, run 2 | 2nd, 4th, 6th | 38th, 152nd, 202nd |
| Self-citation generator, run 3 | 4th, 1st, 1st | 39th, 153rd, 178th |

The three ranks follow the three unit choices above. The Naibbe cipher turns Latin into text shaped like Voynich words. The generator copies and alters its own earlier words and encodes nothing. Both "look Hebrew" to the method, and the enciphered Latin does not look Latin. [Greshko's cipher](https://doi.org/10.1080/01611194.2025.2566408) · [Timm and Schinner's generator](https://doi.org/10.1080/01611194.2019.1596999)

A letter-for-letter Hebrew text would have to pass this test, and the whole book passes it. A verbose cipher of another language, or text with no message, passes it as well. Word patterns depend almost entirely on word length and repeated letters. Hebrew's lead also disappears in Currier A and the herbal pages once glyph groups are joined.

## Reproduce

```
python scripts/reproduce.py hebrew-ranking
```

The script reads the two pinned transcriptions and the files in `inputs/languages/`. It needs no network access and finishes in about a minute. Random draws use a fixed seed.
