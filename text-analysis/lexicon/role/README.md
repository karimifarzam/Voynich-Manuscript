# What can a hidden word’s neighbors tell us about its meaning?

Given the anonymous words of another part of Alberti’s *De pictura*, the model identified **et, in, non and de** as its first choices from 40 candidates. Given Peter of Eboli’s Latin book of baths, the same rule placed **none of the six target words in the top five**, although all six occur in its candidate list. This failure of transfer between two readable Latin works limits what similar profiles can say about the unknown Voynich language. [Fixed method](DESIGN.md) · [Scores and random controls](calibration.csv) · [Each correct answer’s rank](known-answers.csv)

The model received two independent sets of opaque word codes. It could observe whether each neighbor was common or rare and which side it occupied. It had no access to spelling, cognates or the test codebook. It fitted six templates on 7,623 tokens in odd-ordinal sections of Alberti. The six identities were fixed before scoring. Language and the candidate list were given in the Latin benchmark. The text of *De balneis* is a 34-section corpus of 2,551 words in verse. It is smaller than the 7,140-word held-out Alberti set and differs in author, subject and form. The comparison cannot isolate the effect of any one difference. [Latin corpus and editions](../../patterns/transfer/METHODS.txt) · [Primary texts used](../../../inputs/latin/sections.jsonl)

| Known-text test, 40 candidates | First of 6 | Top five | Mean reciprocal rank | One-sided probability under within-frequency-block label shuffles |
|---|---:|---:|---:|---:|
| Ordered context, Alberti | 4 | 5 | .736 | .001 |
| Frequency only, Alberti | 2 | 6 | .597 | .009 |
| Ordered context, Peter of Eboli | 0 | 0 | .071 | .709 |
| Frequency only, Peter of Eboli | 2 | 4 | .534 | .009 |

The frequency rule alone ranked both *et* and *est* first on Peter’s text. Accuracy depends on the scoring criterion: the context procedure identified more Alberti words exactly, while frequency placed all six in its top five. Within Alberti, the first guess for *est* was *sunt*. Both belong to the Latin verb *esse*, “to be.” The intended singular form ranked sixth. The exact-identity test scored that as a miss. In Peter’s text the first guess for *est* was *aquam*, a form of “water.” [Prediction rows](rankings.csv) · [Latin verb forms](https://classics.osu.edu/Undergraduate-Studies/Latin-Program/Grammar/Paradigms/Irregular-sum) · [Latin dictionary](https://logeion.uchicago.edu/aqua)

## The same six probes in Voynichese

| Latin template | IT even quires | IT odd | ZL even | ZL odd |
|---|---|---|---|---|
| et · and | shey | cheor | dar | o |
| in · in/into | shey | sho | dy | o |
| non · negation | dal | cheor | dar | y |
| ad · to/toward | chy | daiin | sheey | o |
| de · from/about | otaiin | chdy | otaiin | daiin |
| est · is | chor | cheol | okain | s |

Each entry is the **closest profile**, even when the closest is a poor match. “o” attracted three different probes on ZL odd quires. Both editors gave *de* the same candidate on the even quires, and both changed candidates on the odd quires. No template met our calibration criterion on both known Latin tests. These rows record six attempted identifications with their failures. Grammar, underlying language and encoding remain open. [All top-three rankings and distances](rankings.csv)

Run `python text-analysis/lexicon/role/probe.py --output build/lexicon-role` from the repository root. A lower squared Hellinger distance means closer neighbor distributions. Distances under the separate frequency rule use logarithmic differences and have a different scale.
