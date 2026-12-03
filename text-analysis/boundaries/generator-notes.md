# A word generator on blank Voynich pages

A model trained on the even quires produced an end-to-opening association of **0.177 bits** at clear spaces on the odd Zandbergen–Landini pages. The real pages gave **0.168 bits**. At drawing gaps and line breaks both values were close to zero. The same generator produced too many strong associations across wide spaces, repeated openings on successive lines too often, and never generated a spelling absent from training. Its small vocabulary explains why it can reproduce a property of neighbouring signs while failing to reproduce the words on a page. [All results](generator-metrics.csv)

## What the model received

The training quires were 2, 4, 6, 8, 10, 12, 14 and 20. The test quires were 1, 3, 5, 7, 9, 11, 13, 15, 17 and 19. They contain 134 transcribed pages or panels per edition. These pages are held out of model fitting. Earlier descriptive studies had already examined the entire manuscript when the hypothesis was chosen. [Dated design](../../research/protocols/generator.md) · [Split counts](generator-split.csv)

A blank page specified paragraph and line boundaries, the number of available word slots, gaps made by drawings, clear and doubtful separators, label positions, and which slots had uncertain readings. The width-aware version also received a three-level gap measurement where available. The rectangle positions were aligned to the source transcription before erasing the words. Their widths and availability can therefore convey indirect information about real handwriting. The generator received no test word lengths, glyphs, Currier groups, hand identities or subjects of illustrations. All three models use the same slots and the same inventory of training words. The procedure supplies the layout; it makes no prediction about where an illustration or a line break belongs. [Rectangle source and limits](../../inputs/geometry/NOTICE.md)

The generator chooses one initial EVA unit, then samples a whole training word with that opening. Its empirical word choices distinguish paragraph writing from labels and favour training words used in the same right-edge position. Sparse distributions back off towards more general training counts. They use eight pseudo-observations per step.

- **Layout only** chooses its opening from the slot's position.
- **Edge** also uses the ending of the word it just generated when a space separates the slots. A continuation line can use the opening of the previous continuation line. Drawings and line and paragraph breaks reset the horizontal context.
- **Edge and width** further conditions an in-line transition on a measured width band, when available.

At no stage does a generated word condition on its real held-out predecessor. Replacing every clean source form with a dummy string after the width alignment reproduces the same blank skeleton and the same generated example, verified in both editions. [Generator](generator.py) · [Real and generated excerpts](generator-examples.csv)

## What changes when the generator sees an edge or a width

Values are excess mutual information in bits, using the same adjacent-pair rules and within-page shuffled baseline as the boundary study. Negative values near zero reflect sampling. The columns report means over 32 independent simulated manuscripts on the same odd-quire skeleton. [Scoring method](common.py) · [Five boundary classes](junction.py)

| Zandbergen–Landini, odd quires | Real | Layout only | Edge | Edge and width |
|---|---:|---:|---:|---:|
| Doubtful space | 0.463 | 0.002 | 0.472 | 0.526 |
| Clear space | 0.168 | 0.000 | 0.182 | 0.177 |
| Drawing gap | −0.008 | 0.004 | 0.000 | −0.001 |
| Line break | −0.007 | 0.000 | −0.001 | 0.001 |
| Paragraph break | 0.038 | 0.007 | −0.013 | 0.003 |
| Measured space, −6 to 3 pixels | 0.359 | 0.000 | 0.206 | 0.361 |
| Measured space, 6–9 pixels | 0.134 | 0.000 | 0.182 | 0.142 |
| Measured space, 12–30 pixels | 0.055 | 0.002 | 0.175 | 0.128 |

For the width-aware model, the real ZL clear-space result falls within the model's central 95% simulation interval (0.165–0.195). The narrow-space result falls below it (0.484–0.581), and the 12–30 pixel result also falls below it (0.093–0.156). The real drawing, line and paragraph estimates all lie inside their intervals. Only 118 paragraph breaks were available, giving a wide interval there. By construction the model drops the preceding word at such breaks, so a near-zero result there tests the consequences of a specified reset.

Takahashi has no doubtful-space category. Its clear-space result was 0.179 in the source and 0.182 in the width-aware simulations. Its three measured-width bands gave 0.355, 0.124 and 0.050 in the source, against 0.362, 0.122 and 0.131 in the simulations. In this edition the model overstates wide-gap association enough to reverse the ordering of the middle and widest bands. The two editions describe one manuscript. Their agreement checks sensitivity to transcription.

## Where word generation fails

| Measure | ZL real | ZL edge and width | IT real | IT edge and width |
|---|---:|---:|---:|---:|
| Successive line starts matching, relative to shuffled starts | 0.467 | 0.820 | 0.468 | 0.835 |
| Distinct paragraph forms occurring once | 66.3% | 40.3% | 67.6% | 40.7% |
| Paragraph tokens with a spelling absent from training | 15.9% | 0% | 16.9% | 0% |
| Initial q among eligible label openings | 1.4% | 2.7% | 1.3% | 4.1% |
| First label tokens with a spelling absent from training | 48.6% | 0% | 52.9% | 0% |

For successive starts, 1 means matches occur as frequently as expected after permuting line openings within paragraph. The real pages show substantially stronger avoidance. For labels, the eligible openings are the existing register study's `o` plus a gallows, optionally preceded by `q`. Even the rarely observed initial `q` is overproduced on average. Its ZL rate only just falls inside the simulated interval; the Takahashi rate falls below it.

At the 646 ZL first-label positions, a generated word exactly matched the source in about 0.10% of slots. At 682 IT positions it matched in about 0.20%. Moving generated labels among the slots of their own panel and label kind gives essentially the same success rate. Single-member groups are fixed by that comparison. The source lettering was revealed only to score the completed replicas. A mechanism that selects labels from a shared dictionary without seeing what an illustrator drew has no way here to recover the relation between a particular label and its subject.

## Checks and reproduction

An artificial manuscript had an opening probability of 85% after one ending and 15% after the other, only across clear spaces. On 3,600 held-out clear-space pairs the observed excess was 0.372 bits, the trained edge generator produced 0.415, and the layout-only model produced approximately zero. The positive control detects the planted link but overstates its held-out magnitude. The simulation interval holds training parameters fixed. Independent artificial openings gave excess near zero for both versions, as did the planted manuscript's 300 drawing gaps. [Control results](generator-controls.csv)

From the repository root, run the following command. The program uses the packaged transcriptions and verified word rectangles, Python and NumPy. It writes the four CSVs linked above. The generators use seeds 40861201 through 40861232; each excess calculation uses sixteen within-page permutations. The simulation intervals are empirical quantiles of 32 replicas and do not represent uncertainty in the training parameters.

```sh
python text-analysis/boundaries/generator.py --output build/generator
```

These results are a comparison of mechanisms on a known layout. A speaking or writing system, an encoder with alternative spellings and a process without semantic content could each exploit local graphic context. This experiment establishes neither the origin of a historical mechanism nor a translation.
