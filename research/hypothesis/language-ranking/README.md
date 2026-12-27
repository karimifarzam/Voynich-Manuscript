# What language might the Voynich Manuscript use?

**My first hypothesis is a predominantly Jewish Aramaic text with Hebrew quotations and terminology. My confidence is low.** The strongest alternative from the history of European medicine and astronomy is Latin. The manuscript’s language remains unidentified.

[The essay](https://farzamkarimi.com/projects/voynich/#essay) began with the case for Hebrew. The later comparison gave Jewish Aramaic a separate place among the candidates. It came first on average in each of eight sections. That moved Aramaic up my list. The idea that the book uses **both** languages comes from a historical analogy. The model had no category for a mixture.

## How I rank the possibilities

This is a judgment about which historical possibilities deserve attention. It assumes the writing represents language. The order combines context and statistical resemblance, and carries no numerical probabilities.

| Rank | Hypothesis | Why I put it here |
|---|---|---|
| 1 | Jewish Aramaic with Hebrew | Aramaic led the section study. The *Zohar* offers a precedent for Aramaic exposition interwoven with Hebrew scripture. No switch between languages has been identified in the Voynich. |
| 2 | Medieval Hebrew | Hebrew and a medieval Hebrew sample from the *Kuzari* scored well in the [earlier word-pattern comparison](../../../interpretation/hebrew-ranking/README.md). The later study gave weaker results for Hebrew. |
| 3 | Latin | A plausible language for a learned European book bringing plants, medicine and astronomy together. Its position here rests on historical context. |
| 4 | Judeo-Italian | A possibility if both an Italian setting and a Jewish readership can be established. Both remain open questions. |
| 5 | A northern Italian vernacular | A local language could suit a practical handbook. The illustrations alone cannot locate its writers or identify their speech. |
| 6 | Arabic or Judeo-Arabic | Both offer relevant comparisons for medicine and astronomy. The circulation of that knowledge through translation makes the subject matter a weak guide to the book’s language. |
| 7 | Other Aramaic varieties, including Mandaic | Ritual water and celestial imagery motivated a [Mandaean comparison](../../../interpretation/mandaean-origin/README.md). Evidence connecting the makers to that tradition is sparse. |

Under the first hypothesis, a writer might explain a teaching in Aramaic, quote scripture in Hebrew and use local names for plants or ingredients. [*Zohar*, Bereshit](https://www.sefaria.org/Zohar%2C_Bereshit.1) illustrates the first two uses. The proposal about plant names is more speculative. No Voynich passage has established any of those roles. Currier A and B describe differences in the writing, and neither has an identified language.

## What the comparisons found

| Comparison | Closest results | What limits the inference |
|---|---|---|
| [First 20 passages](tradition-ranking.csv), rows marked `all` | *Sefer Yetzirah* 1–6, then *Zohar*, Bereshit 1–20 | A small, deliberately selected set. [Editions of the five Jewish selections](tradition-sources.csv) |
| [Expanded to 27 passages](Voynich-language-study.pdf#page=4) | Ezekiel 40–48, *Sefer Yetzirah*, then *Zohar*, Bereshit | The repetition of one Hebrew phrase accounts for 24 of Ezekiel’s 32 consecutive identical pairs. |
| [Later study of 54 selections](Voynich-section-study.pdf#page=4) | Consonantal Hebrew Genesis, *Zohar*, Bereshit, then Targum Onkelos on Genesis | All three draw on Genesis. They share source material, and 33 of the 54 selections are Hebrew or Jewish Aramaic. |

The last comparison cannot tell us whether the manuscript tells a creation story. The *Zohar*’s high placement also does not establish a Kabbalistic origin. Aramaic still led the whole-manuscript comparison when the researchers removed the *Zohar* selections.

### Why the statistical ranking differs from mine

In the [34-language comparison](Voynich-section-study.pdf#page=2), Jewish Aramaic received **23.7% of the model vote** across the manuscript. Māori came second, Dutch third, Hebrew seventh and Latin twentieth. A separate run that split Hebrew by period placed medieval Hebrew 16th of 35. The model pooled several Jewish Aramaic traditions. It did not distinguish Mandaic, Judeo-Italian or Judeo-Arabic as separate candidates.

Three checks keep my confidence low.

- **Changing the spellings barely affected the lead.** In two samples drawn across the manuscript, shuffling signs while preserving their positions changed roughly 95% of written groups. Aramaic still came first in all 200 trials. The model can reproduce that result from how signs occupy positions within groups.
- **Changing the reference samples changed the winner.** With equal numbers of training blocks per language, Aramaic and Māori each led in 10 of 20 runs.
- **Even the closest match was distant.** All 72 readings of the eight sections fell outside the distance range of the 119 known selections. The nine readings per section reuse the same pages.

The strongest finding concerns how frequently particular signs appear at the ends of written groups. The historical analogy suggests one way a multilingual book could work, but we have yet to identify a single passage where its writer moved from one language to another.

## Inspect the evidence

| Saved study | Report | Tables |
|---|---|---|
| Earlier comparison of running text and selected passages | [Five-page PDF](Voynich-language-study.pdf) | [Workbook](Voynich-rankings.xlsx) · See *Passages* and *19 books*. |
| Hebrew and Jewish Aramaic across the eight sections | [Seven-page PDF](Voynich-section-study.pdf) | [Workbook](Voynich-section-tables.xlsx) · See *Main rankings*, *Closest texts*, *Period*, *Shuffles* and *Equal samples*. |

The earlier vocabulary comparison put Hebrew first. Its often-quoted **12%** measures how often that method identified a known language correctly, 8 times in 66 checks. It gives no probability that the Voynich is Hebrew. See [the validation table on page 2](Voynich-language-study.pdf#page=2).
