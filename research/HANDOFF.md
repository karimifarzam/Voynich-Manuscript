# Research handoff

The deposit records the investigation through **1 December 2026**. The firmest result is that the dependence between neighbouring words is tied to the page: it needs the two words to stand close together and disappears across drawings and line breaks. The follow-ups below are proposals. Their outcomes have not been measured.

## What became of the earlier proposals

| Earlier proposal | Status |
|---|---|
| Test whether the preceding word predicts an optional `q` on unseen leaves | Done. Holding out each quire, layout context removes 0.100 bits of 0.922 per word, with a positive gain in 14 of 15 quires and in every hand tested. [Result](../boundaries/README.md#4-predicting-q-on-unseen-quires) |
| Test endings against a copying explanation | Partly done. The endings predict the next word within a line and not across a line break, so the effect is the neighbour link seen from the left. A fitted copying generator has not been built. See item 5 |
| Test a property of the `otoky` and `otaly` captions with new raters | Retired. Each caption occurs twice, and no design with so few cases can decide anything. [Reason](AUDIT.md#removed) |

## 1. Build a generator that respects the page

**Start here.** Two 2026 papers state that no published generator or cipher reproduces the link between word edges. The boundary study now says what such a generator must do: pair endings with openings when two words stand close, weaken the pairing as the gap grows, drop it after a drawing or a line break, open successive lines differently, and leave labels without `q`.

1. Take the fitted effects and pair frequencies as the specification. [Context effects](../boundaries/q-context-effects.csv) · [Pair table](../boundaries/junction-pairs.csv) · [Openings by context](../boundaries/openings-by-context.csv)
2. Write the smallest procedure that produces a line word by word, choosing each opening from the previous ending and the position. Fit it on even quires only.
3. Score generated pages for odd quires with the existing programs: `junction.py` for the five boundary classes, `registers.py` for line starts and labels, and the share of word forms that occur once.

A short procedure that passes all three would show that the layout effects need no hidden content. A consistent shortfall would show what else the text contains.

## 2. Measure the gaps in ink

The word rectangles are a third reading of the page on a 3-pixel grid. They are not measurements. Sample about 2,000 junctions from Yale's images, balanced between favoured pairs (`y` then `q`), avoided pairs (`r` then `q`, `y` then `a`) and neutral ones, and measure the ink gap without knowing the pair. [Rectangles and their limits](../inputs/geometry/NOTICE.md) · [Pair spacing so far](../boundaries/pair-gaps.csv)

If favoured pairs are closer in ink, the spacing result stands on the page itself. If they are not, the correlation of −0.61 reflects how the rectangles were drawn.

## 3. Test vertical neighbours with coordinates

Successive lines avoid the same opening, at about half the chance rate. Caniatti and Claude report that words are copied from the line above but not column by column. They had no coordinates. With the rectangles, compare each word with the word physically above it and with words elsewhere in the line above, at equal distance in reading order. [Line-start result](../boundaries/line-start-repeats.csv) · [Their claim](knowledge-base/05-word-boundaries-and-models.md#3-line-breaks-and-drawings)

Resemblance that follows physical position would point to copying by eye. A talk on vertical patterns is scheduled at the University of Malta on 9 December 2026 and should be read first.

## 4. Follow other variant choices across a drawing

The initial `q` is one of several two-way choices. Others are `k` or `t`, `sh` or `ch`, `-ey` or `-dy`. Caniatti and Claude find that such choices persist for two or three words, and say they lacked the data to tell whether this survives a drawing. The reader here marks 681 drawing gaps. Apply the displacement test to each choice. [Displacement method](../boundaries/junction.py)

## 5. Fit a copying generator to the ending result

Carried over. Fit the copying rate and allowed edits on training quires, generate passages, and score real and generated text on the same reserved forms in both directions of the quire split. [Earlier method](../decipherment/paradigms/METHODS.txt) · [Line-break result](../boundaries/ending-reach.csv)

## 6. Repairs

- Move the earlier analyses to the one reader that keeps separators, line positions and page variables. [Reader](../boundaries/ivtff.py)
- Rerun the herbal against pharmaceutical classifier with frequent spelling habits such as `eo` removed. [Why](AUDIT.md#needs-work)
- Write each prediction and its scoring rule to a dated file before running the test.
- Merge the four folders that test whether a label recurs in nearby text.

## Results to compare against before trying another reading

| Proposal | Existing check |
|---|---|
| Give initial `q` or `qo` a fixed plaintext value | Its rate depends on the left neighbour, the distance to it and the line above. It is 65% after a close `y`, 15% after a drawing and about 1% on labels. [Boundary study](../boundaries/README.md) |
| Read the text as a finished composition copied onto the page | Line breaks and drawings fall where neighbouring words are unrelated. None of 400 displaced layouts matches. [Displacement test](../boundaries/layout-displacement.csv) |
| Treat a recurring ending as grammar | The endings predict the next word only within a line. [Ending reach](../boundaries/ending-reach.csv) |
| Identify a zodiac word from one animal | One fixed substitution fits at most two of ten standard Latin names on the correct panels. In the primary test, 496 of 499 shuffled panel assignments fit at least two. [Name tests](../decipherment/names/METHODS.txt) |
| Assign a recurring number to a wheel label | `oky` and `okary` are five positions apart on Leo and three on Scorpio. The cross-sheet position test performed near chance. [Wheel tests](../decipherment/calendar/README.txt) |
| Treat f66r as two copies of the f57v ring | The best match is four entries out of 34 after testing all 136 choices of quarter, origin and direction. [Ring comparison](../decipherment/ring/README.txt) |
| Look up a plant label in the nearby text | 13 of 164 found against 12 expected, and 16 against 15.25 with the initial `q` ignored. [Label lookups](../boundaries/labels-without-q.csv) |
| Carry a period cipher value into Voynich | A similar shape has different values in two contemporary keys, and a literal Latin Q or QUA is far too rare. [Sources and test](../patterns/transfer/METHODS.txt) |

For a new reading, save the folio and locus, the exact rule, the unused leaf on which it predicts a result, and the result under a comparable false assignment. The notes on the Linear B, Egyptian, Copiale and Mary Stuart decipherments show what independent confirmation looked like. [Historical case studies](../decipherment/historical)
