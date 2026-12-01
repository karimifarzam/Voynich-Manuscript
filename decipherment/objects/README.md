# Can an original-script caption predict a visible plant part?

Two masked raters scored 21 plant drawings. Five drawings carried two previously untested recurring captions. Across the three visible traits, drawings with an identical caption agreed slightly less often than controls from the same illustrated rows (0.722 on a 0–1 scale, control mean 0.750, exact upper-tail p = 163/243 = .671). On f99r both raters saw a narrow segmented body without three elongated root strands at fragment 70, and several splayed strands at fragment 84. Both captions read **oky**. Fragment 85 shares the strands and carries a different caption, **okeoly**. [Folio 99r at Yale](https://collections.library.yale.edu/catalog/2002046?child_oid=1006246) · [Fragment numbers and placements](https://voynich.nu/q19/index.html#f99r)

## The original two-caption lead

In each edition's 194 plant-fragment loci, **otoky** has precisely two clear occurrences and **otaly** has two. All four belong to the previous f88r/f99v comparison. An exact prediction on a third caption is unavailable for either form. Zandbergen–Landini has 164 unambiguous single-token loci, Takahashi has 171, and 129 match exactly between them (123 distinct forms). The four earlier drawings were excluded from these masked sheets. Search counts refer to plant-fragment loci and say nothing about whether a form occurs in an ordinary paragraph. [Quire 15](https://voynich.nu/q15/index.html#f88r) · [Quire 19](https://voynich.nu/q19/index.html#f99v) · [Editions](https://voynich.nu/transcr.html)

Two prospective extrapolations were scorable. Exactly one agreed, same-length caption differs from either original word in just one EVA character. **otory**, on f102v2.8 (fragment 219), changes the k of otoky to r. Both raters called the drawing a broad blade and saw no spindle. They gave both flanking controls the same calls. On f101v.8 (fragment 189), Zandbergen–Landini records **ot[o:a]ly**, admitting otaly as an alternative, while Takahashi records **otala**. Neither rater saw a three-strand root bundle, the appearance suggested by the two original otaly examples. A single substitution can distinguish wholly different words, and EVA characters are editorial representations of shapes. One case is a near-spelling and the other is a disputed reading. [f102v2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006252) · [f101v right-hand panel](https://collections.library.yale.edu/catalog/2002046?child_oid=1006251)

After the masked trial, a separate search also allowed one insertion or deletion. It found **otalsy** (f89r2.32), **otal** (f99v.27), and **otaldy** (f101v.2), each one edit from otaly. These three are recorded in caption-census.csv, outside the scored set. [f89r2](https://voynich.nu/q15/index.html#f89r2) · [f99v](https://voynich.nu/q19/index.html#f99v) · [f101v](https://voynich.nu/q19/index.html#f101v)

## Masking and controls

Five caption forms recur within the 129-agreement subset. Two supplied the original hypotheses. The remaining three are otoldy, oky and okol. We tested all three otoldy objects and both oky objects. The two agreed okol occurrences were excluded together. On f88r the middle group has five fragment-caption loci but only four plant drawings designated for the row in the specialist index. I could not assign locus .15 to a single isolated plant part with confidence. On f102v2.7 a further possible instance reads okol in Zandbergen–Landini and otol in Takahashi. The exact-caption trial therefore covers two distinct caption types. Each exact-caption occurrence was accompanied by two nearby comparisons on its own row. The same design supplied two comparisons for each of the two extrapolations, making 21 drawings. The five caption occurrences in the main statistic come from five rows on three panel faces on just two physical leaves (f89 and f99). [f88r layout](https://voynich.nu/q15/index.html#f88r)

The image preparer knew the identities, selected the comparison images and masked the context. Two other AI raters independently reviewed the identical randomized sheets without the specimen key, caption identities or access to one another's scores. Crops isolate the plant part as closely as practicable. Some pale roots meet the crop boundary, and some residual script strokes or neighboring pigment remain visible. The raters were free to record uncertainty. These are two readings of the same scans, not independent botanical identifications or a double-blind historical experiment.

The three features were defined before scoring.

- **B**, a bundle of at least three slender strands extending from one root-like crown or body. Each strand should extend about three times its own maximum width. Short hairs and branches of a leafy stem were excluded.
- **S**, a coherent swollen spindle widest around the middle and tapering toward both ends. Leaf outlines, near-globes and simple horizontal shafts were excluded.
- **L**, at least one broad leaf blade with a discernible attachment to the object.

The feature counts for which both raters supplied determinate scores were 16 of 21 for B, 18 for S, and 19 for L. They agreed on 15/16, 18/18 and 19/19, respectively. No specimen received a definite spindle call from either rater. This makes the spindle feature uninformative for separating the two other caption identities. Several scores are difficult: the pale outlines of fragments 25 and 79, looping laterals and short fringe could all be classified differently.

Each pair of objects earns a feature agreement score of 1 for equal clear ratings, 0 for opposing ratings, and 0.5 if either is uncertain. Average first across the three features, then across same-caption pairings within each identity, then equally across the two identities, and finally across the two raters. The control enumerates every way of choosing one drawing per row, three choices in each of five rows. Per-rater enrichment p values were .667 and .728. The test concerns the selected row groups. Their root-heavy visual repertoire, rarity of the words and concentration on few leaves strongly constrain any inference. A meaning such as texture, use, preparation or another unpictured attribute is still possible. No plant caption acquired a secure lexical definition in this test.

## Reproduction

The two blind JPEG sheets, crop key, individual ratings, feature definitions and decoded results accompany the scripts. The source images are from pages 162, 175, 176, 180 and 181 of the supplied [Internet Archive PDF](https://dn721207.ca.archive.org/0/items/TheVoynichManuscript/Voynich_Manuscript.pdf). Inputs for the text check are [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt) and [IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt). Run the following from this directory. PDF and text inputs are identified by SHA-256. The scoring script only uses the Python standard library. Rebuilding the sheets additionally requires Pillow and PyMuPDF.

```sh
python3 make_blind_sheets.py /path/to/Voynich_Manuscript.pdf .
python3 test_object_scores.py . /path/to/transcriptions
```
