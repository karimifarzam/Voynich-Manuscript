# What repeats beside a repeated plant?

Seven illustrations on the f102 foldout closely resemble parts of plants depicted in full elsewhere. Two further correspondences occur on f89. Testing all nine visual pairings, the associated blocks of prose share less vocabulary on average than the matched controls. The registered folds and shapes may have been copied into two contexts, or the two texts may describe different aspects of the same plant. One surviving shared phrase deserves a close look.

## Two captions on the same two leaves

Reversing the question turns up a positive comparison. Find plant-fragment captions (IVTFF Lf) that both editions read identically as a single unambiguous token, then search for repeated captions across leaves. The 129 eligible captions on 15 panels yield 123 forms. Five forms recur. One cross-leaf panel pair, f88r and f99v, shares two distinct captions, **otoky** and **otaly**. On f88r, otoky and otaly are adjacent in the top row, beside fragments 4 and 5. On f99v, the same two appear apart and in reverse order in the top row, beside fragments 102 and 99 respectively. [f88r image](https://collections.library.yale.edu/catalog/2002046?child_oid=1037112) · [f99v image](https://collections.library.yale.edu/catalog/2002046?child_oid=1006247)

The annotated plate in this directory marks all four positions. Fragment 4 is a broad brown spindle with a pale central strip and projecting rootlets. Fragment 102, sharing its caption, is a faded narrow form with reddish cross-bands. Fragments 5 and 99 both have multiple long roots. Fragment 5 has pale looping strands and an attached green leaf, while fragment 99 has dark roots fanning from an oblique crown. A broad leaf above-left of fragment 99 belongs to a neighboring drawing. Similarity in root structure is real but broad. The captions could distinguish parts, qualities, plants or another feature. Neither label identifies a species.

Shuffling captions over the 129 retained positions preserves form frequencies and the number of positions per panel. Each shuffled manuscript is searched for its maximum overlap between any two panels from different physical leaves. The observed maximum of two or more shared forms appeared in 8,503 of 50,000 draws (upper-tail p = .1701). The top-row coincidence is descriptive, discovered after the pair was picked out. It was not a prespecified test condition. Label convergence alone cannot establish deliberate semantic correspondence.

## A traceable phrase

The root drawn on f18v and fragment 212 on f102r2 share a distinctive cluster of hooks and a curved tip. In the corresponding paragraphs, the sequence **qokol daiin** occurs in the seventh line on f18v and the eighteenth transcribed locus on f102r2. The f18v line repeats qokol immediately after the pair. Both transliterations agree on the two-word sequence. The older plant-label test found that the caption on the fragment, **koldarod**, occurs nowhere on the herbal page. [Herbal page](https://collections.library.yale.edu/catalog/2002046?child_oid=1006109) · [Fragment panel](https://collections.library.yale.edu/catalog/2002046?child_oid=1006251) · [Petersen fragment numbers](https://voynich.nu/q19/index.html#f102r2)

Across the manuscript, qokol daiin occurs within a line on seven panels in Zandbergen–Landini and eight in Takahashi. Both editions include other herbal pages, a different pharmaceutical panel (f89v1), and the final star-marked section (f104v). The bigram could be a recurring expression shared across genres. Assigning it the name of this root, a use, or an instruction would require independent evidence. The only other shared adjacent-word sequence anywhere among these nine pairs, **chol daiin**, occurs on 31 or 32 panels. Exact strings and locations are in shared-bigram-locations.csv.

## Checks across the sample

| Comparison | Zandbergen–Landini | Takahashi |
| --- | --- | --- |
| Seven herbal pages matched to panels on f102, observed / null mean similarity | 0.0446 / 0.0517 (p = .876) | 0.0356 / 0.0422 (p = .990) |
| All nine pairings, observed / null mean similarity | 0.0488 / 0.0547 (p = .827) | 0.0389 / 0.0454 (p = .892) |

The comparison covers all nine of Stolfi’s strong herbal–pharmaceutical pairings. René Zandbergen's folio index supplies fragment numbers and panel names. One foldout indexed f89v3 by Stolfi has its text filed under f89v2 in these editions. Roots, leaves and even their pose can agree when other plant parts differ. Every proposed plant match remains a comparison of drawings. [Stolfi’s illustrated pairings](https://www.ic.unicamp.br/~stolfi/EXPORT/projects/voynich/work/projects/voynich/Notes/091/report/report_091.html) · [f89 foldout](https://voynich.nu/q15/index.html#f89v2) · [f102 foldout](https://voynich.nu/q19/index.html#f102r1)

The search ranks every candidate pharmaceutical panel for each full-page plant. The f48v–f89v2 and f32v–f102r2 pairs both rank first among the 16 candidates in Zandbergen–Landini; their Takahashi ranks fall to seventh and ninth. On f32v the dark pointed flowers and long curved root are prominent. The same root, and possibly a similar flower, appears in fragment 206. On f48v, jagged or lobed leaves and a branching root echo fragment 54 on f89v2. One can see both resemblances in the scans regardless of the change in text rankings. The fragment-54 caption chokam does recur on a different herbal page, f52r. That drawing has long, pointed leaves and a conspicuous red loop at the base. An isolated word match there has weaker visual support. [f32v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006137) · [f48v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006169) · [f89v2](https://collections.library.yale.edu/catalog/2002046?child_oid=1006234) · [f52r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006176)

The same illustrated list offers one further strong pair linking two full-page herbal drawings, f39r and f95r2. Both belong to Currier B, though Davis assigns them to different hands. Their paragraph texts share no within-line adjacent-word pair in either edition. Among candidate targets of the same hand and variety as f95r2, the target ranks fourth of six in Zandbergen–Landini and fifth in Takahashi. In the reverse direction f39r ranks thirteenth and fourteenth of 20, respectively. This single exploratory case gives little indication of copied wording. [f39r](https://collections.library.yale.edu/catalog/2002046?child_oid=1006150) · [f95r2 on the foldout](https://collections.library.yale.edu/catalog/2002046?child_oid=1006241)

## How the comparisons work

The script uses paragraph loci only. EVA stands for European Voynich Alphabet, a transliteration of written shapes. It splits on certain or uncertain spaces and retains unambiguous lower-case EVA words. Adjacent words must stay on the same transcribed line and cannot straddle an illustration gap or rejected token. The two editions are run separately. They measure sensitivity to editorial choices on a single set of physical pages.

The prespecified score is a cosine of word-count vectors. Each word's weight is (1 + natural log count) multiplied by (1 + natural log of ((1 + number of panels) / (1 + panels containing the word))). The reference comprises 128 herbal panels and 16 pharmaceutical panels with surviving paragraph text. A score of one would mean equal relative weighted profiles. Document frequency in the pair table counts panels in this 144-panel reference.

The seven f102 pairings all involve herbal pages assigned to Currier A and Davis hand 1, and the target panels are on a single foldout. The exact test assigns the seven herbal pages in every possible way to its three matched panels while preserving the observed panel totals of two, four and one. There are 105 distinct assignments. It asks if the drawings pick out the right prose on this very leaf. The reported p is the proportion scoring at least as highly as the genuine pairing.

The all-nine comparison keeps each pharmaceutical panel fixed. It samples alternative herbal pages of the same quire, hand, Currier variety and side of leaf as the original. The recto and verso pair for f48 stays on a single alternative physical leaf. The eight source leaves remain distinct, and a random assignment may include an actual source. This comparison uses 20,000 accepted random draws and the (1 + exceedances)/(1 + draws) upper-tail convention. The seeds and source hashes are fixed. The two tests answer related questions on overlapping observations. An independent book, reliable text segmentation around individual fragments, or a historical key could change the picture.

A pharmaceutical paragraph often sits near several plant fragments and a container. Another limitation is that the strongest matches cluster on two physical leaves. Thus a low score can cover a different function, uncertain prose boundaries, grammatical or cipher variation, or genuinely different subject matter. These comparisons test verbatim wording and its distribution. They do not identify the plaintext.

## Reproduction

Download [ZL3b-n.txt](https://www.voynich.nu/data/ZL3b-n.txt) and [IT2a-n.txt](https://www.voynich.nu/data/IT2a-n.txt) into a directory called inputs. The script checks their SHA-256 digests. Python 3.10 or higher with its standard library suffices.

```sh
python3 test_plant_prose.py inputs output
python3 repeated_fragment_captions.py inputs output
```

The output tables contain the control results, exact words and adjacent pairs for each drawing match, overall locations of the recurring pairs, and the additional within-herbal comparison. No drawing correspondences were selected by their word scores.
