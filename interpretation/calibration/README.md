# How well can adjacent pages predict a lost illustration?

We hid surviving blocks of one, two and six leaves, the lengths of the six numbered gaps. The prediction was the illustrated section of the nearer surviving boundary. A one-leaf trial used the preceding verso to predict the hidden recto and the following recto to predict its verso. We scored against the ZL folio catalogue and also tested a simple alternative that always chose the most common section outside the hidden run. [Protocol committed before the test](DESIGN.md) · [All side predictions](hidden-sides.csv) · [Scores, including the herbal-only and other-section subsets](results.csv)

| Hidden leaves | Agreement of surviving ends | Sides predicted correctly | Correct with the majority rule | Complete runs predicted correctly |
|---|---|---:|---:|---:|
| 1 | Same section | 147/148 | 108/148 | 73/74 |
| 1 | Different sections | 7/12 | 1/12 | 1/6 |
| 2 | Same section | 263/268 | 204/268 | 65/67 |
| 2 | Different sections | 13/20 | 3/20 | 1/5 |
| 6 | Same section | 539/540 | 504/540 | 44/45 |
| 6 | Different sections | 36/48 | 11/48 | 1/4 |

One failure is easy to see. The two sides surrounding leaf 76 depict figures and pools. F76r instead presents text with a row of isolated signs. The study can predict a general neighborhood fairly well while missing an entire kind of page inside it. At length six, 504 of the 540 same-ended test sides were herbal. The long run of surviving plant illustrations supplies much of the apparent precision. The overlapping trials reuse leaves, and original binding order and losses need not be random. These fractions describe the surviving book in its present order. No percentage here measures the chances that a particular lost side contained a plant or a word. [f76r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006210) · [Modern collation and order hypothesis](https://journals.openedition.org/digitalmedievalist/2331)

For f12, both ends and the intact remainder of the gathering favor plant entries. For f109–110, both ends and the rest of the gathering favor text with marginal stars. For f59–64, a single prediction from the nearer end has little support for the full sequence. The Capricorn–Aquarius proposal for f74 relies on the independently recognizable zodiac series, an additional clue unavailable to the boundary-only rule. The lost gatherings around f91–92 and f97–98 introduce an uncertainty the intact-leaf experiment cannot simulate. [Predictions at all 28 positions](gap-predictions.csv) · [Physical evidence for the six losses](../losses/README.md)

Run the check with the standard library from the repository root.

```sh
python scripts/reproduce.py lost-sections
```
