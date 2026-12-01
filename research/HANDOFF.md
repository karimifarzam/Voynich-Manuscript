# Research handoff

The deposit records the investigation through **30 November 2026**. The strongest repeatable result describes how words are written across a space. The illustrated labels and the ring sequences provide firmer evidence for the function of a piece of writing than for its literal meaning. The three follow-ups below are proposals. Their outcomes have yet to be measured.

## 1. Test whether the preceding word predicts an optional q on unseen leaves

**Start here.** The existing experiment compares the same base spelling at the same ordinal position on the same panel and in the same paragraph-opening condition. In ZL it retains 346 matched sets across 64 panels. The preceding edge differs substantially between the prefixed and bare forms. This measures an association within matched observations. Out-of-sample prediction across leaves is the next question. [Matched results](../decipherment/nulls/matched-tests.csv) · [Code and extraction rules](../decipherment/nulls/q-prefix.py) · [Earlier work and full method](../decipherment/nulls/README.txt)

1. Run `python scripts/reproduce.py q`. Inspect f108v.8 and f108v.50 in the facsimile. Each has the same preceding word at the same position, followed by different q choices. Preserve these cases when formulating any rule. [Paired examples](../decipherment/nulls/cases.csv) · [Yale image](https://collections.library.yale.edu/catalog/2002046?child_oid=1006265)
2. Compare a baseline using the base spelling and line position with a model that also knows the preceding ending. Hold out complete quires. Fix smoothing, the target spelling policy and the eligible word positions before examining held-out answers. Report which stems, hands and quires supply comparable examples.
3. Report held-out log loss, the number of observations, results by quire and the effect of dropping similar adjacent spellings. A gain confined to one hand or one illustrated section would narrow the inference. A gain across reserved quires would give a concrete constraint for a proposed generator, cipher or linguistic account.

## 2. Test endings against a copying explanation

An analysis trained on even-numbered quires found the trio `-dy / -ey / -ol`. Its endings slightly improved prediction of the next spelling on unseen stems in odd quires. Reversing the split selected a different trio. Removing near-repetitions weakened the original result. The open question is whether a simple model of local copying can reproduce that asymmetry. [Held-out families](../decipherment/paradigms/held-out-families.csv) · [Sensitivity results](../decipherment/paradigms/sensitivity.csv) · [Methods](../decipherment/paradigms/METHODS.txt)

Start with `python scripts/reproduce.py endings`. Preserve the original stem partition. Fit the copying rate and allowed edits using training quires only. Score actual and generated passages on the same reserved forms, and include both directions of the quire split. Local copying that matches the observed association would reduce the case for grammatical endings. A residual in multiple quires would identify a narrower grammatical hypothesis worth testing.

## 3. Test a specific property of the botanical captions

Only two clear fragment captions apiece read `otoky` and `otaly`. Those four objects generated the original spindle and root-bundle guesses. All four have already been inspected. At f99r, an independently tested caption, `oky`, occurs beside two different-looking roots. A new test needs a property that could plausibly survive this difference and fresh observations on which to score it. [Caption census](../decipherment/objects/caption-census.csv) · [Illustrated counterexample](../decipherment/objects/plant-test-plate.pdf)

The forms `otalsy` (f89r2.32), `otal` (f99v.27) and `otaldy` (f101v.2) surfaced in a subsequent search allowing one insertion or deletion from `otaly`. They are leads, and their proximity in spelling is already known. Specify a predicted feature and same-row controls before seeing new image judgments. Use new raters who have not seen the key. Record uncertain crop boundaries and disagreements. Success would support a candidate word family. One edited sign can also produce an unrelated word. [Prior scoring rules](../decipherment/objects/scoring-rule.txt) · [Image-to-caption assignments](../decipherment/objects/crop-key.csv)

## Results to compare against before trying another reading

| Proposal | Existing check |
|---|---|
| Identify a zodiac word from one animal | One fixed substitution fits at most two of ten standard Latin names on the correct panels. In the primary test, 496 of 499 shuffled panel assignments fit at least two. [Name tests](../decipherment/names/METHODS.txt) |
| Assign a recurring number to a wheel label | `oky` and `okary` are five positions apart on Leo, three on Scorpio. A rotation or reversal cannot reconcile both. The cross-sheet position test performed near chance. [Wheel tests](../decipherment/calendar/README.txt) |
| Treat f66r as two copies of the f57v ring | The best match is four entries out of 34 after testing all 136 choices of quarter, origin and direction. Neighbouring-line and outer-column checks also explain little. [Ring comparison](../decipherment/ring/README.txt) · [Outer-column register](../decipherment/ring/f66-left-pairs.csv) |
| Carry a Milanese or Florentine cipher value into Voynich | A similar shape has different functions across contemporary systems. Literal word-initial Q or QUA transfer gives a much lower rate in the tested Latin controls. [Sources and test](../patterns/transfer/METHODS.txt) |

For a new reading, save the folio and locus, the exact rule, the unused leaf or document on which it predicts a result, and the result under a comparable false assignment. The notes on the successful Linear B, Egyptian, Copiale and Mary Stuart decipherments show what independent confirmation looked like. [Historical case studies](../decipherment/historical)
