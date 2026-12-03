# Do five planet names account for the words beside the zodiac figures?

The zodiac pictures give us a sign to start from. On f. 73v the central figure is a human archer carrying a crossbow. A Bavarian manuscript independently identifies a comparable figure with the rubric *Sagittarius*. The five words we tested as possible planet names failed on the Voynich leaf reserved for validation. Two identical words on the Sagittarius page would even require different planetary meanings under the strict reading.

![A historical Sagittarius rubric over a kneeling crossbowman, beside the Voynich crossbowman in the centre of f. 73v.](sagittarius.jpg)

Left, Heidelberg, Universitätsbibliothek, Cod. Pal. germ. 291, f. 16v, Bavaria, after 1477 and before 1496. The rubric begins *Sagittarius*. Its archer kneels and aims to the right, with a crescent above him. Right, Beinecke MS 408, f. 73v, supplied PDF p. 134. Its archer stands, directing the crossbow down and left. The later, Latin-script month annotation under his feet and the surrounding Voynich-script words are different kinds of evidence. The published Heidelberg comparison helps identify the picture. A planetary title for any surrounding label still requires a textual test. [Heidelberg catalogue](https://heidicon.ub.uni-heidelberg.de/detailext/578115) · [Yale folio](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207) · [Earlier comparison by Ponzi and Worley, 2015](https://stephenbax.net/?p=1656)

## How an external table makes predictions

In Ptolemy’s *Tetrabiblos* I.20, the table headed “Terms according to the Egyptians” assigns each of thirty successive degrees within a sign to a named planet. Its five runs have unequal lengths, and their order varies between signs. For Scorpio, Mars governs the first seven positions, Venus the next four, Mercury the next eight, Jupiter the next five, and Saturn the last six. For Sagittarius the succession is Jupiter 12, Venus 5, Mercury 4, Saturn 5, Mars 4. This yields different predictions on the two faces of the same Voynich leaf. The sign names and the planetary meanings come from an external source. The assumption that a Voynich figure takes one degree and its label names its ruler is ours. [Robbins’s edition and table, 1940, pp. 97–99](https://penelope.uchicago.edu/Thayer/E/Roman/Texts/Ptolemy/Tetrabiblos/1B*.html#20) · [All twelve historical rows](bounds.csv)

There is a historical reason for trying this particular vocabulary. A late fifteenth-century astrological manuscript, London, British Library, Sloane 702, ff. 12r–13r, carries tables of terms, decans and degrees from Alcabitius. The catalogue dates the volume to around 1482. This attests the use of such tables and does not establish that Sloane 702 uses the exact numerical version tested here. Other traditions furnish competing interpretations. An Augsburg *Astrolabium planum* of 1488 depicts **three** faces of Aries, ruled by Mars, the Sun, and Venus. An undifferentiated guess such as “these figures concern planets” would conceal the difference between those systems. [Bavarian Academy’s manuscript catalogue](https://ptolemaeus.badw.de/ms/458) · [Cambridge University Library, three faces of Aries](https://cudl.lib.cam.ac.uk/view/PR-WHIPPLE-STORE-00060-00003-00006)

The training diagrams were Aries, Taurus, Cancer, Leo, Virgo and Libra. The two Aries half-pages and the two Taurus half-pages were joined in manuscript order. Pisces and Gemini have incomplete sequences of figure labels and were excluded. We numbered the labels in transcription order and left unreadable or multiword labels in their slots. For each of the five rulers, the training procedure chose one specific word whose spelling resembled the other labels assigned to that ruler more closely than those assigned to the other four. Each of the five choices had to be different. The two faces of the separate physical leaf f. 73 took no part in selecting them. [Protocol and exact scoring](protocol.md) · [Modern folio inventory and figure counts](https://ic.unicamp.br/~stolfi/voynich/work/Notes/040/data-sections/zod)

| Planetary meaning proposed for testing | Zandbergen–Landini word | Takahashi word |
| --- | --- | --- |
| Jupiter | `orchey` | `osaiisal` |
| Mars | `otalsar` | `otalsar` |
| Mercury | `oeeodaiin` | `airolm` |
| Saturn | `oteoly` | `octho` |
| Venus | `okydy` | `otolaiin` |

Each choice occurred at only one training locus assigned to its ruler. The Mars candidate, `otalsar` on f. 71r.8, is the sole choice common to both transcriptions. We tested the literal prediction that it would occur again in the Mars runs of Scorpio and Sagittarius. Neither editor records it anywhere among the unbroken, fully readable single-word labels of those two faces. The same holds for each editor’s other four proposed words. [Individual candidates and source loci](word-candidates.csv)

## What happened on the held-out leaf

| Test on f. 73r and f. 73v | Zandbergen–Landini | Takahashi |
| --- | ---: | ---: |
| Readable single-word labels | 55 of 60 | 58 of 60 |
| Literal fixed-name matches | 0 | 0 |
| Closest candidate has the historically predicted meaning, with tied nearest forms sharing credit | 11.5% | 14.5% |
| Mean for all 900 independent rotations of the two degree tables | 18.1% | 18.2% |
| Rotations scoring at least as well as the printed order | 841/900 | 785/900 |
| Recovery after five distinct artificial planet words were inserted at the same readable positions | 100% | 100% |

These references preserve each sign’s local spellings and the historical lengths and order of the five planetary runs. The two transcriptions describe the same object. They provide a sensitivity check on editorial choices and do not double the sample size. Fitting an origin and direction separately on the odd slots and scoring the remaining even slots gave 31.8% (26 slots) in Zandbergen–Landini and 15.8% (28 slots) in Takahashi. That secondary estimate depends strongly on the transcription. It uses part of each test face for calibration. [Detailed results](results.csv) · [Results by sign](per-sign.csv)

Three contradictions are inspectable in both transcriptions under the fixed order.

| Same visible word in EVA | First predicted meaning | Second predicted meaning |
| --- | --- | --- |
| `ykey` | Saturn, Sagittarius slot 26, f. 73v.28 | Mars, Sagittarius slot 29, f. 73v.31 |
| `okeody` | Mars, Scorpio slot 6, f. 73r.7 | Jupiter, Sagittarius slot 5, f. 73v.6 |
| `oky` | Jupiter, Scorpio slot 24, f. 73r.26 | Saturn, Sagittarius slot 23, f. 73v.25 |

The first example occurs within a single drawing. Reversing the numbering or moving its origin can change these particular predictions. Counting different words avoids the question of where reading starts. In Zandbergen–Landini, Scorpio has 27 distinct readable words in 28 slots and Sagittarius 25 in 27. Takahashi has 28 in 29 and 26 in 29. Five invariant whole words cannot account for this variety. Some local resemblances do occur. For example, the Zandbergen–Landini words `okeey` and `okeedy` at f. 73r.10–11 both resemble its proposed Venus form `okydy` and land in the Venus run. Such cases coexist with a worse-than-rotated average on the full leaf. [Every held-out label, expected meaning and prediction](held-out-slots.csv)

This rules out a simple five-name list and gives no evidence for these five particular word-to-planet identifications. A label might give a personal name, the individual degree’s image, a prognosis, or a longer expression that includes a varying planetary marker. The test also cannot distinguish an unrelated encoding from an incorrect choice of historical table or reading order. It licenses no new lexical translation.

## Reproduction and image credits

Run from the repository root with Python 3.10 or newer. The script verifies both transcription checksums and uses only the standard library. It reads the two raw IVTFF files and the local transcription of Ptolemy’s table. The four generated CSVs also contain a deliberately planted control, identified by the `condition` column.

```sh
python text-analysis/lexicon/anchors/planetary_bounds.py --output /tmp/voy-planetary-bounds
```

The figure uses two unaltered IIIF regions placed side by side and resized to a common 280-pixel height. Pixel rectangles use the original scan origin at top left. Heidelberg region `255,172,850,515` of 1366 × 2094 was requested at width 540. The university marks the reproduction Public Domain Mark 1.0. Yale region `1385,1395,545,575` of 2979 × 3724 was requested at width 355. The Yale folio is a medieval public-domain work under the library’s open-access policy. [Heidelberg crop](https://digi.ub.uni-heidelberg.de/iiif/2/cpg291%3A016v.jpg/255,172,850,515/540,/0/default.jpg) · [Heidelberg IIIF manifest and rights](https://digi.ub.uni-heidelberg.de/diglit/iiif/cpg291/manifest.json) · [Yale crop](https://collections.library.yale.edu/iiif/2/1006207/1385,1395,545,575/355,/0/default.jpg) · [Yale reuse policy](https://library.yale.edu/policies/reuse)
