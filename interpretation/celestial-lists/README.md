# Do Jewish name lists fit the order of labels on the wheels?

**No list fits better than chance, and the test would have seen one that did.** Across 100 comparisons of a wheel with a list, three reached p ≤ 0.05 where five are expected. Every list was detected in 100 of 100 trials when planted under a secret one-to-one substitution. The closest fit is the Hebrew zodiac names on the twelve rim labels of f67v1. [All comparisons](results.csv) · [Planted-list check](planted-check.csv) · [Lists and sources](lists.csv) · [What each wheel shows](../wheels/README.md)

## The idea

A wheel with twelve labels might carry the twelve Hebrew months or the twelve Latin winds. The labels cannot be read. Any letter-for-letter substitution still preserves three things: which names begin with the same letter, which end with the same letter, and which are long or short. The Hebrew months, for example, have four names beginning with *alef* and three with *tav* at fixed places in the year.

For each wheel and each list of the same length, the script tries every starting point in both directions and scores agreement on those three features. It then scores 1,000 random orders of the same names in the same way. A real list should beat nearly all of its shuffles. This asks less than the earlier whole-word tests, which required every letter of a name to fit one key. [Earlier zodiac-name test](../jewish-mysticism/zodiac.md) · [Earlier test of the 72 Names](../jewish-mysticism/names/README.md)

## Result

| Wheel | List | p, ZL | p, Takahashi |
|---|---|---:|---:|
| f67v1, twelve rim labels | Hebrew zodiac signs | 0.013 | 0.017 |
| f68v2, twelve sector texts | Latin months | 0.022 | 0.072 |
| f69v, 28 radial entries | Hebrew lunar mansions (Abraham bar Ḥiyya) | 0.21 | 0.22 |
| f69v, 28 radial entries | Arabic lunar mansions | 0.46 | 0.63 |
| f69r, 22 radial texts | Names of the 22 Hebrew letters | 0.30 | 0.52 |
| f57v, ring of 17 single signs | 17-word childbirth list, *Sefer ha-Razim* | 0.81 | 0.20 |
| f67v1, seventeen rays | The same 17-word list | 0.21 | 0.26 |

Jewish lists reached p ≤ 0.05 in 2 of 58 comparisons and Latin lists in 1 of 40. The lists also include the Hebrew months, the tribes in birth and camp order, the twelve faculties of *Sefer Yetzirah*, Latin signs, the twelve winds and the twelve apostles.

**The f67v1 fit is the one to follow up.** It is the best result in both transcriptions. Its alignment starts at Capricorn and runs backwards, and it rests mostly on name length (correlation 0.66 to 0.73). One comparison in a hundred at p = 0.013 is ordinary. A follow-up should fix the alignment first and then predict something unused here, such as the star groups drawn in the wedges.

**Two leads from the literature fail here.** *Sefer ha-Razim* has a list of seventeen words to be written four times, and the f57v ring repeats seventeen signs four times. The ring repeats one sign eight places apart. The list repeats its last word. The match in Takahashi's reading (p = 0.008 at first) came from four unread signs, all transcribed "?", being counted as one sign. With unread signs kept distinct it is 0.20. The 22 radial texts of f69r begin with only five different signs, so they are not one letter per spoke.

## Limits

The test covers one-to-one substitution of full names. It says nothing about abbreviations, lists not tried, or a cipher in which one letter has several signs. Starting points and directions are searched, and the shuffles receive the same search. Abraham bar Ḥiyya's mansion names come from Sela's edition. The *Sefer ha-Razim* list comes from an online transcription that has not been collated with the critical edition. [Research notes on the lists](../../research_notes/Voynich%20Jewish%20handbook%20new%20evidence/claim6_name_lists.md)

## Reproduce

```
python scripts/reproduce.py celestial-lists
```

The script needs numpy and no network access. It takes about a minute and uses a fixed seed.
