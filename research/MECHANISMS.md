# What the page patterns can tell us about a message

**Continued in [Spacing, spelling and word order](SPACING.md).**

**1 December 2026 · Continuation of revision `06cc8c2`.** The earlier study established that the opening of a Voynich word depends on the preceding ending at nearby positions. This follow-up asks which writing procedures can produce the pattern, where their predictions fail, and how directly it can be seen in the ink. [Illustrated report](../publications/pdf/mechanism-study.pdf) · [Dated experimental designs](protocols/)

## One book with a recoverable message

A public modern Voynich-like manuscript shows the same broad within-line / across-line contrast as the historical one. We independently verified the modern example’s known plaintext with the upstream decoder and public test key. All 608 bytes matched. Its creator, Davide Caniatti, describes how the word counts carry the message while a separate arrangement procedure favours certain neighbours. The result gives a concrete reason to keep content and the statistical mechanism distinct. [Source, release and verification](../inputs/voynichizer/NOTICE.md)

| Ending-to-opening association on 204 shared panels | Modern fixture | Historical ZL | Historical IT |
|---|---:|---:|---:|
| Within lines, pooling separators | 0.1891 bits | 0.1976 bits | 0.1761 bits |
| Across a line break within a paragraph | 0.0027 bits | −0.0055 bits | −0.0031 bits |

These are mutual information estimates after subtracting a within-page shuffle baseline. Values close to zero can fall slightly below zero. The modern model used the historical corpus in development and specifically targets edges. This comparison uses one released example. Its format does not identify a drawing gap or a doubtful space. No key, language or historical descent follows from this resemblance. [Counts, intervals and scope](../text-analysis/boundaries/published-generator-notes.md)

## A small procedure that can be made to fail

We trained a separate generator using the even quires of each edition and produced words on the layouts of the odd quires, 134 held-out panels per edition. The generator receives the number of slots, separators, paragraph and label positions, and, where available, a coarse gap width from registered rectangles. It chooses each new word from the training vocabulary using its own previous generated ending. Its controls withhold first the width and then the previous ending. The odd-quire observations were available to earlier descriptive research. [Protocol](protocols/generator.md) · [Examples, artificial controls and details](../text-analysis/boundaries/generator-notes.md)

In ZL the width-aware model reproduced **0.361 bits** at the closest spaces against **0.359** observed. At wide ordinary spaces it produced **0.128** against **0.055**. It repeated the previous line’s opening much too often. Only **40.3%** of its word types appeared once, compared with **66.3%** of actual word types in the held-out paragraph material. The model has no mechanism to coin unseen forms. It also assigns particular labels to their actual positions at about the rate achieved by shuffling. Both editions expose similar weaknesses. [All scores](../text-analysis/boundaries/generator-metrics.csv)

## What the other tests resolved

| Question | Result |
|---|---|
| Does simple local copying explain the earlier ending effect? | Predicting the next spelling from real contexts, the fitted copier accounts for about **0.001 bits** of the **0.043** ZL and **0.035** IT forward association on matched targets. Free-running passages cover fewer reserved forms and give broader results. The reverse split is inconclusive. A more flexible copying process remains possible. [Comparison](../text-analysis/boundaries/copying-notes.md) |
| Does a word unusually resemble the one directly above it? | In IT, 5.87% of 358 matched words agreed with the physically aligned spelling to within one EVA-unit edit, versus 5.59% for comparable flanking words. Difference **+0.28 percentage points**, 95% quire-bootstrap interval **−2.10 to +2.58**. This bounds one kind of vertical copying. It gives little information about copying from anywhere on the previous line. [Two comparison designs](../text-analysis/boundaries/vertical-notes.md) |
| Do spelling choices persist beyond q? | Across ordinary spaces, choosing k/t, sh/ch, or -ey/-dy agreed with the preceding choice **2.76–4.60 percentage points** more often than a matched baseline in ZL. IT gives the same direction. Only **22–38** adjacent drawing-gap pairs in ZL can test each variant. A reset at a drawing remains unresolved. [Adjusted comparisons and examples](../text-analysis/boundaries/variant-notes.md) |
| Do herbal and pharmaceutical pages separate by vocabulary? | The chance of seeing eo on a late herbal word is **25.06%**, almost identical to **25.18%** for pharmaceutical words; early herbal is **4.93%**. Although eo alone gives 96.8% balanced accuracy across held-out quires, it calls all four leaves in the only mixed quire pharmaceutical. That accuracy is weak evidence for subject matter. [Results by leaf and quire](../text-analysis/corpus/section-spelling.md) |

## What the actual ink adds

A single AI visual reviewer scored 111 candidate spaces on f103r–f105v with their glyph-pair classes hidden. Of 72 usable cases, the median normalized width was 13.5 pixels for favoured pairs, 16 for avoided pairs and 16 for neutral pairs. Pooling the 768- and 1,536-pixel-high images in raw pixels actually reverses the ordering (11, 10 and 10). Three further points limit the inference. All six faces are in quire 20; one face contributed 31 usable cases; and only two faces passed both high-confidence independent checks on row and word position. On those two, only 16 usable cases remain, with medians of 13, 15 and 15.5 pixels. Eight of 13 candidates whose editorial boxes touched or overlapped showed plainly separated word bodies in the measured band. Five were unscorable. A word box can locate a candidate but cannot by itself establish ink contact. [Measurements, exclusions and audit](../text-analysis/boundaries/ink/README.md) · [Reviewed examples](../text-analysis/boundaries/ink/review-examples.png)

The best next test is physical: examine why the new generator leaves too much dependence at wide spaces, using measurements that can be independently repeated on the scan. A second useful target is to generate the observed supply of new spellings while preserving the constraint on successive line openings. Both questions give a model a concrete chance to fail again. [Handoff](HANDOFF.md)
