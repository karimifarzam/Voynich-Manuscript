# Kaufmann 244 and the twelve star labels of f67r2

**One of nine securely transcribed names can fit at a time under a shared one-to-one key.** A shorter comparison finds a common two-unit ending at four of five predicted positions. The fifth position breaks the pattern, and the longer three-unit ending agrees at only two of four positions.

## Which spellings enter the check

The Hebrew Academy’s entry for the fifth firmament gives twelve names in Budapest, Kaufmann 244, then assigns them in their written order to the months from Nisan to Adar. The manuscript is Italian and dates to the seventeenth century. It tests how a different witness affects the result from Morgan’s edition. It postdates the Voynich parchment. The comparison was added after the first spelling test and examination of the surviving labels. [Hebrew Academy, final block on p. 17](https://maagarim.hebrew-academy.org.il/Pages/PMain.aspx?mishibbur=627000&page=17) · [Dapsens, manuscript table, p. 59](https://research.dial.uclouvain.be/server/api/core/bitstreams/d7e2e78c-bd69-4aea-8c62-a0ea2907f41e/content) · [Morgan, printed pp. 73–74 and Appendix p. 90](https://dn710109.ca.archive.org/0/items/solomonic-cycle-magic/Sepher%20ha-Razim.pdf#page=100)

| Month position | Kaufmann reading | Month position | Kaufmann reading |
|---|---|---|---|
| 1 | שעליאל | 7 | פחדרון |
| 2 | רגהיאל | 8 | יל?ד?נג |
| 3 | דירואור | 9 | או?ד?נגור |
| 4 | תענבון | 10 | מפניאל |
| 5 | תרו?ד? | 11 | אשבדרום |
| 6 | גרמואל | 12 | אכדביאל |

The Academy marks uncertain letters with question marks. Positions 5, 8 and 9 remain in the twelve-slot alignment and are excluded from full-name scoring. Ordinary and final forms of a Hebrew consonant count as the same letter. Each target caption is the full clean IVTFF star-label locus, f67r2.52–63 in order, joining any internal spaces. Each of the 48 alignments permits one of twelve source starting points, either direction around the wheel, and a consistent forward or backward reading within captions. The longest circular run also preserves gaps at the three excluded positions. [Original comparison design](DESIGN.md) · [Voynich f67r2](https://www.voynich.nu/q09/index.html#f67r2)

| Edition and unit definition | Most compatible complete names | Alignments attaining the maximum | Most sharing two units at five sites | Most sharing three units at four sites |
|---|---:|---:|---:|---:|
| ZL, grouped EVA | 1/9 | 42/48 | 4/5 | 2/4 |
| ZL, individual EVA characters | 1/9 | 43/48 | 4/5 | 2/4 |
| IT, grouped EVA | 1/9 | 43/48 | 4/5 | 2/4 |
| IT, individual EVA characters | 1/9 | 42/48 | 4/5 | 2/4 |

At the catalogue starting point, for example, f67r2.57 reads **otardy**, and its aligned Kaufmann name **גרמואל** has six different consonants. Two six-unit sequences with all different units are compatible in isolation. The search found no second name compatible with the same key in any alignment.

## What the shared endings show

Kaufmann and Morgan agree on five positions ending in **אל** (1, 2, 6, 10, 12), and on four ending in **יאל** (1, 2, 10, 12). For each set, the test finds the most frequent target ending of the appropriate width among the predicted sites. The same ending can also occur elsewhere. The two signatures overlap, and their outcomes are dependent.

- **Two units.** In both editions a single alignment out of 48 gives 4/5, beginning at position 1 and reading both captions and the wheel forward in catalogue order. The captions at f67r2.52, .53, .61 and .63 all end in EVA **a r**. The fifth predicted caption, f67r2.57, ends in **d y**. These are the only four **a r** endings in the twelve captions in the forward direction.
- **Three units.** The same alignment gives **e a r**, **d a r**, **k a r**, **d a r** at the four predicted sites. Only f67r2.53 and .63 share a three-unit ending. Seven of the 48 alignments tie at 2/4. The repeated endings supply no value for any EVA sign.

For context, hold the twelve captions exactly as transcribed and replace the marked month positions with **every possible same-size set**. Give every control the same search over starting point, directions and choice of shared ending. At two units, **168 of 792** five-position sets (21.2%) reach at least 4/5. At three units, **all 495** four-position sets reach at least 2/4. These reference frequencies are identical for both editions and unit definitions. They measure how readily the selected wheel accommodates position sets under this search. They do not estimate the probability of a particular medieval source.

## Reproduction

Run the following from the repository root. The script validates both Hebrew position signatures, tests a rotated and reversed encoded list, writes 576 alignment-level cases, and prints the exact reference counts above.

~~~sh
python -B interpretation/sefer-ha-razim/month-names/variants.py
~~~

[Scoring and source spellings](variants.py) · [Alignment-level results](variants.csv)
