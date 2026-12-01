# Study history

For the present hypothesis, start with the [six claims](../README.md). This history preserves the observations, commands and open questions recorded at each earlier stage. It runs from the most recent investigation to the initial studies.

## Jewish texts, ritual and illustrated comparisons

**Jewish bridal plants and the Voynich, continuing `33ad86c`.** Read the [historical evidence and folio comparisons](../interpretation/bridal-plants/README.md). Reinspect f83v's spray and both sides of the slit on f82 with the [19-face register and six photographs](../interpretation/bridal-plants/figures/README.md). For identifiable period gestures use the [Catalan Haggadah, Krems contract and Hamburg immersion](../interpretation/bridal-plants/images.md). Run `python scripts/reproduce.py bridal-plant-phrases` for the Hebrew quotation test.

**The Sukkot plants, celestial growth and the female figures, continuing `8231be9`.** Start with [the six claims tested against named sources and folios](../interpretation/sukkot/README.md). The strongest positive lead is the f83r six-ended hub and single conduit, with the rare `olsaiin` recurring in herbal prose on f2r. The roles and direction of flow remain to be independently identified. Use the [whole-gathering water survey](../interpretation/sukkot/water/README.md), [all 129 herbal panels](../interpretation/sukkot/herbal/panels.csv), [four-name tests](../interpretation/sukkot/names/README.md), and [Libra against nine other signs](../interpretation/sukkot/connections/README.md). Replay `sukkot-connections`, `sukkot-plants` and `sukkot-names` with `python scripts/reproduce.py`.

**The 24 ornaments, continuing `6e6ce28`.** The [source and folio comparison](../interpretation/bridal-ornaments/README.md) tracks the number into medieval texts, the 24 labeled stars on f68r2 and the 24 letters of the liturgical response after the Shema. Replay `bridal-counts`, `bridal-names` and `bridal-prayer` independently with `python scripts/reproduce.py`. The [star plate](../interpretation/bridal-ornaments/counts/f68r2-59-stars.jpg) and the [1372 Rebekah miniature](../interpretation/bridal-ornaments/images.md) are the most useful places to begin visual review.

## Ritual comparisons and competing explanations

**The bride and the Mandaean comparisons, continuing `091a475`.** The [source audit](../interpretation/feminine/README.md) traces the bridal bath to a *Zohar* witness dated about 1400 and distinguishes Meryey, Ruha, Simat Hiia and women participating in baptism. The [folio observations](../interpretation/feminine/pools/observations.csv) retain the ambiguous head gesture on f80r. Run `python scripts/reproduce.py feminine-labels` for [three tables and the f75v name test](../interpretation/feminine/test/README.md). An independent reviewer can use the 19 Yale links to mark the giver, object and recipient in any proposed bridal scene, then compare the results with this first reading.

**Ranking the whole-book explanations, continuing `10965ea`.** Start with the [three candidates and what would change their order](../interpretation/ranking/README.md), the [historical case matrix](../interpretation/ranking/comparators/matrix.csv) and the [comparison of cipher and text-generation models](../interpretation/ranking/writing.md). Run `python scripts/reproduce.py ranking-entries` to reproduce the comparison across paragraph breaks and `python scripts/reproduce.py ranking-gatherings` for the alignment of illustration changes with physical gatherings. The region and line tables include exclusions and the results unfavorable to a recipe or booklet reading. A future proposed key should predict an item on a new leaf under the same sign rules before its source is revealed.

**Purpose of the manuscript, continuing `3dab7fe`.** The [comparative study](../interpretation/purpose/README.md) ranks the Flood, purification and concealed-magic proposals against a 1443 health handbook and other dated witnesses. Run `python scripts/reproduce.py purpose-local` to check six tables for the [15-leaf caption-to-prose test](../interpretation/purpose/test/README.md). The [31-panel visual check](../interpretation/purpose/seal/README.md) records the actual geometry of Voynich wheels alongside the *Sworn Book* seal. For a discriminating next test, specify one independent sign, material or ritual role and a predicted second passage before decoding it.

**D’Imperio on the bathing women.** The [source comparison](../interpretation/baths-text/dimperio/README.md) transcribes Figure 13 by folio, compares the objects on f83v with the plant on f90r1 and distinguishes Jewish narrative bathing scenes from Kabbalistic diagrams. The [two f78r labels](../interpretation/baths-text/dimperio-check.md) can be checked directly in the concordance.

## Hebrew and historical writing systems

**Rainer Hannig’s Hebrew proposal, continuing `b3bac20`.** The [source audit](../interpretation/hannig/README.md) distinguishes Hannig’s actual words from the English summary. Start with f43r.8 and f112v.9, where his exact sign sequence for “times” recurs, and f108v.40, where his prefix rule predicts six successive instances of one verb form. The [three-transcription comparison](../interpretation/hannig/opening/README.md) gives the local evidence and a command to rebuild it from Claston’s edition. Run `python scripts/reproduce.py hannig-prefix` for the [Hebrew grammatical comparison](../interpretation/hannig/test/README.md).

**The 2017 Jewish-physician article, continuing `5a48f7c`.** The [audit](../interpretation/skinner-claim/README.md) traces Skinner’s claim to his own words, a historical river-fed immersion pool, contemporary therapeutic bathing imagery, comparative fortifications and documented herbal practice. Run `python scripts/reproduce.py herbal-headings` to replay the [Paris–Voynich comparison](../interpretation/skinner-claim/headings/README.md) and check both result tables.

**Jewish mysticism, continuing `73898a2`.** The [comparison and open leads](../interpretation/jewish-mysticism/README.md) link individual Voynich folios with dated Jewish witnesses. Start with the [Brescia and Rosettes illustration](../interpretation/jewish-mysticism/diagrams/README.md) and the [four-caption run on f73v that fails on the fifth](../interpretation/jewish-mysticism/names/README.md). Six commands reproduce twenty new quantitative tables: `python scripts/reproduce.py kabbalah-names`, `kabbalah-gates`, `kabbalah-acrostic`, `kabbalah-zodiac`, `kabbalah-circles` and `kabbalah-rose` (pass each name to the same runner). Source words, eligible loci, alternatives and checks on known answers are deposited next to each study.

**Astromagia and medieval ciphers, continuing `c02ab26`.** The [study and source images](../interpretation/astromagia-ciphers/README.md) compare historical substitutions, alternate scripts, and ritual letter wheels. The Occitan [degree table](../interpretation/astromagia-ciphers/degrees/README.md) and an attested [Hebrew formula](../interpretation/astromagia-ciphers/formula/README.md) give independently specified candidate texts. Replay the whole-caption and prefix comparisons with `cipher-degrees` and `cipher-degree-prefix`. Use `cipher-formula` for the Hebrew inscription. Reproduce [the Fontana word-edge comparison](../interpretation/astromagia-ciphers/test/README.md) with `python scripts/reproduce.py cipher-fontana` and [the reader-spacing experiment](../interpretation/astromagia-ciphers/spacing/README.md) with `python scripts/reproduce.py cipher-spacing`.

**Sefer ha-Razim, continuing `def2d26`.** The [study](../interpretation/sefer-ha-razim/README.md) compares identified Hebrew, Latin and Castilian witnesses with Voynich f67r2 and all nineteen bathing faces. Replay the [twelve name tests](../interpretation/sefer-ha-razim/month-names/README.md), [variant spellings and suffix controls](../interpretation/sefer-ha-razim/month-names/variant-note.md) and [zodiac caption rearrangements](../interpretation/sefer-ha-razim/text/README.md). A new hypothesis should specify the historical witness, one physical target, and a second-folio prediction before fitting any sign values.

## Stars, folios and word recurrence

**Pleiades investigation, continuing `46d8336`.** [Historical witnesses and results](../interpretation/pleiades/README.md). The named Jewish handbook adds independent evidence for the book–Moon–Pleiades association. The cluster and connector labels on f68r3 each occur once in both editions. A different star label recurs beside a plant part. [Repeatable word searches](../interpretation/pleiades/text/README.md) · [Two fixed sky templates](../interpretation/pleiades/geometry/README.md)

**Interpretive atlas, continuing `94fa9a0`.** The [full reading and evidence](../interpretation/README.md) links every surviving panel and all 28 conjectural lost sides. The [reader index and rebuild commands](../interpretation/reader/README.md) cover 253 localized readings, two diplomatic text indexes, signs, motifs and historical controls. A high-value next test is the bifolium that joins f78v to f81r. Freeze pictured junctions, endpoints and lexical predictions on one portion before testing the other. Preserve every failed prediction. [Bifolium and repeated forms](../interpretation/baths-text/README.md) · [Source and donor trail for missing pages](../interpretation/reconstructions/README.md)

**Word atlas and semantic tests, following `640c298`.** [Start with the results and exact search commands](../lexicon/README.md). The complete two-edition index includes literal source addresses, sparse similarity vectors, word and glyph order, and separate readings at doubtful spaces. Six attempts to identify Latin word roles, a medieval planetary-name model, and a photographed-color test have held-out results. The [method plan](../lexicon/METHODS.md) identifies the independent evidence needed for a reading to progress beyond a resemblance.

## Spacing and the writing process

**Spacing study, source check.** The [frame-by-frame walkthrough](../boundaries/reader-spaces/video-walkthrough.md) identifies the manuscript pages in Gheuens’s video, plots all 47 measured survey clips against the votes, and traces his comparison of 296 r–a and 175 r–q junctions to a separate sample. The author’s published analysis replayed from the original response files.

**Current work continues `0a7f8f6`.** All three directions in the prior handoff have been tested. The [visual field guide](../visual-guide.pdf) and [results and next experiments](VISUAL-GUIDE.md#the-next-handoff) cover disputed stroke endpoints, shared-shape spacing, a failed prediction for dain, and dated historical comparisons.

**Previous continuation from `25bbf0c`.** The [new results](SPACING.md) include a two-reader examination of fresh scan lines, externally hand-measured spacing, the same-line width test, the wide-gap model control, productive spellings, the shuffled-message experiment and a held-out caption check. [Illustrated report](../spacing-study.pdf)

The follow-up starts from `06cc8c2`, which added the boundary study, the word rectangles and a historical audit. The earlier tagged deposit ends at `1aacd86`. Both Zandbergen–Landini and Takahashi transcribe the same historical object. The modern fixture is a different object with a verifiable plaintext.

**Earlier baseline.** The [previous results and source tables](MECHANISMS.md) document the models these follow-ups tested. The observations below distinguish properties that a modern procedure can reproduce from those that still need explaining. The research question remains open at the level of words, sounds and messages.

## Where the previous leads stand

| Lead from the 1 December audit | Outcome |
|---|---|
| Predict initial q across quires | The preceding ending and layout improved the existing held-out prediction by about 0.10 bits per eligible word. [Original analysis](../boundaries/README.md) |
| Generate text on held-out page layouts | Completed. Close and middle spaces transfer well when width and previous generated ending are supplied. Wide gaps, successive line openings and productive vocabulary are harder. [Controls and results](../boundaries/generator-notes.md) |
| Inspect a generated book with a message | An October public fixture yielded its known plaintext and reproduced the broad within-line versus across-line contrast. Its format cannot test drawings or labels. [Read-back and measurements](../boundaries/published-generator-notes.md) |
| Compare vertically aligned words | Matched words directly above show no clear advantage over alternatives on the same preceding line. Tests with exact reading-order lag are considerably smaller. [Results](../boundaries/vertical-notes.md) |
| Follow k/t, sh/ch, -ey/-dy across a drawing | Each choice persists across ordinary spaces. Too few drawing junctions have two eligible endpoints to establish how drawing breaks change it. [Results](../boundaries/variant-notes.md) |
| Measure the gaps on the ink | Six-face pilot, 111 candidates and 72 retained. Only two faces (16 retained) passed both independent location checks. A much larger balanced cross-section sample remains open. [Scores and coverage](../boundaries/ink/README.md) |
| Fit copying to the ending result | The explicit local-copy model improves next-word scores but explains little of the forward ending-specific association. The reverse split is inconclusive. [Fits, controls and limitations](../boundaries/copying-notes.md) |
| Test the eo spelling confound | The eo rate alone gives 96.8% balanced accuracy, while all four leaves of the only mixed quire receive the same prediction. [Within-quire check](../corpus/section-spelling.md) |

## Leads recorded before the latest follow-up

The four proposals below describe the earlier research plan. The [current results and remaining experiments](SPACING.md) record what happened when they were tested.

1. **Verify the wide-gap discrepancy on the ink.** At 12–30 pixels between word rectangles, the new generator predicts much more dependence than appears in the real text. Check the [image pilot](../boundaries/ink/) and its coverage before choosing additional pages. Sample multiple hands, define scale in local line-height units, hide the glyph-pair identity while measuring and reserve whole folios for checking. A 2,000-example quota balanced across all three originally suggested groups is infeasible for the two specified avoided pairs: the IT inventory contains only 327 such candidates before registration. Widening that class would change the question.
2. **Separate vocabulary invention from label attachment.** The generator can draw only words seen during training. A next model can introduce new forms from training sign sequences and compare the resulting counts of rare words and rare labels. Predict a label’s placement separately against other objects on the same page. Inventing plausible new spellings and correctly attaching one to an object are distinct achievements.
3. **Compare the two model families on the same withheld sections.** Voynichizer’s released fixture is a model demonstration trained using the full manuscript. Our layout-conditioned model withholds odd quires. Run multiple keys and, if feasible, refit the external model on the same training split before ranking either system. Keep line-start avoidance and wide-space behaviour as separate scores.
4. **Revisit the mixed herbal and pharmaceutical leaves.** Match late herbal and pharmaceutical paragraphs on available layout and spelling features. Report the small number of independent leaves. Evidence of a word tied to an identifiable object on fresh material would support a semantic interpretation more directly than another pooled classifier.

The [dated protocols](protocols/) retain the intended populations and scores. The material had already been examined in earlier studies. These are within-project tests with held-out units and artificial controls. A dated protocol is not an external preregistration.

## Results to compare against before trying another reading

| Proposal | Existing check |
|---|---|
| Give initial `q` or `qo` a fixed plaintext value | Its rate depends on the left neighbour, the distance to it and the line above. Among eligible o-plus-gallows forms, the prefixed share is 65% after clear-space y, 15% after a drawing and about 1% on zodiac labels. [Boundary study](../boundaries/README.md) |
| Assume word forms and positions of breaks are independent | At the actual seams, neighbouring word edges have weaker associations than under all 400 layout displacements tested. [Displacement test](../boundaries/layout-displacement.csv) |
| Treat a recurring ending as grammar | These endings help predict the next word within a line. The estimated advantage across a line break is consistent with chance. [Ending reach](../boundaries/ending-reach.csv) |
| Identify a zodiac word from one animal | One fixed substitution fits at most two of ten standard Latin names on the correct panels. In the primary test, 496 of 499 shuffled panel assignments fit at least two. [Name tests](../decipherment/names/METHODS.txt) |
| Assign a recurring number to a wheel label | `oky` and `okary` are five positions apart on Leo and three on Scorpio. The cross-sheet position test performed near chance. [Wheel tests](../decipherment/calendar/README.txt) |
| Treat f66r as two copies of the f57v ring | The best match is four entries out of 34 after testing all 136 choices of quarter, origin and direction. [Ring comparison](../decipherment/ring/README.txt) |
| Look up a plant label in the nearby text | 13 of 164 found against 12 expected, and 16 against 15.25 with the initial `q` ignored. [Label lookups](../boundaries/labels-without-q.csv) |
| Carry a period cipher value into Voynich | A similar shape has different values in two contemporary keys, and a literal Latin Q or QUA is far too rare. [Sources and test](../patterns/transfer/METHODS.txt) |

For a new reading, save the folio and locus, the exact rule, the unused leaf on which it predicts a result, and the result under a comparable false assignment. The notes on the Linear B, Egyptian, Copiale and Mary Stuart decipherments show what independent confirmation looked like. [Historical case studies](../decipherment/historical)
