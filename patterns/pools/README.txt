Two drawings that cross a fold in Quire 13
=========================================

The watercourses on f78v and f81r can be read together. Two branches leave
the inner edge of the large green basin on f78v. Across the fold, two branches
join the long conduit between the upper and lower basins on f81r. The minimum
pictorial statement is that three occupied basins communicate. Moving from
f78v to f81r follows the branches. Reversing the route is equally compatible
with the ink. There are no flow arrows. Neither an order of treatment nor a
substance, organ or place has been identified. The present binding puts ff79
and 80 between the two drawings.

The second pair depicts figures and a dotted spray at the upper inner margins
of f76v and f83r. The figure on f76v faces toward the fold; the facing portion
of f83r shows the dotted spray curving around another figure's raised object.
The visual unit makes more sense across the two leaves. Assigning a source,
recipient, ritual or medical procedure to those figures would require further
evidence. Both pairs occur on the inner face of a single physical bifolium.

Plain English versions of those readings are “these basins communicate” and
“the figures on these pages participate in one scene.” They paraphrase visible
relations. No Voynich glyph receives an English value in either reading.

What the text contributes
-------------------------

All 20 sides of ff75–84 provide paragraph prose. I compared the 90 possible
verso-to-recto pairs drawn from different leaves of this one gathering, with
five further comparisons restricted to the physically corresponding inner
faces of bifolia. There are also ten same-bifolium comparisons across both
faces, 45 earlier-verso/later-recto comparisons and nine choices of recto for
each fixed verso. The comparator set includes f76r, a predominantly text-only
face of this gathering. The atlas contains illustrations of every side.

• f78v/f81r ranks first of 90 for cosine similarity of whole-page counts in
  both transcriptions (0.796, 0.772) and first among the five inner faces.
  After downweighting vocabulary shared by many pages (TF–IDF), it ranks
  second and third of 90. Removing the three most frequent quire-wide forms
  entirely (shedy, ol, chedy) drops it to 31st and 33rd. On f78v.19 and
  f81r.22 both editions yield “ol chedar” under the main tokenization rule.
  Only these two sides use this exact pair in the quire. ZL marks the space
  on f81r.22 as uncertain; Takahashi records a space. Treat this as a search
  lead. It gives neither word the sense “water” or “basin.”

• The last two paragraph lines of f78v (31–32) and first two of f81r (1–2)
  share zero forms in ZL, and just “shol” in Takahashi. Both editions mark a
  paragraph close at f78v.32 and a new paragraph at f81r.1. The two pages
  share 12/11 distinct within-line two-token sequences in ZL/IT but no
  three-token sequence. There is clearer evidence of coordination in the
  drawing and overall common-word usage than of a continuous sentence.

• f76v/f83r ranks second of 90 for raw frequency similarity in both editions,
  15th/17th with TF–IDF and fifth/fourth after removing the commonest three
  forms. Its two-line boundary (f76v.40–41 → f83r.1–2) ranks first of 90 in
  both, with cosine 0.386/0.375. The overlap consists of chedy, qokaiin,
  shedy, shey and sol. These recurring forms are common in this gathering.
  The low scores when f76v is paired with its presently facing f77r are
  0.074/0.071. The transcriptions mark the close and start of paragraphs at
  the f76v/f83r boundary, so this overlap cannot establish sentence order.

• On f76v.35 the three forms “lchedy qoky saiin” occur together. On f83r.6
  the first two recur in that order, and f83r.20 ends with the latter two.
  In both transcriptions these two two-token sequences are individually
  restricted to those two sides within this quire. The full three-token
  sequence does not recur on f83r. In general, neither visual pair shares
  an intact three-token sequence within a line in this test. Searching many
  phrases after choosing the folios makes these candidates for checking
  elsewhere, not independent evidence of a word’s meaning.

Method and files
----------------
The shared script in ../../corpus/analyze.py fetches the source files and
checks their SHA-256 digests. To reproduce using Python 3.10 or later, run

    python compare_pools.py --inputs /directory/containing/the/transcriptions

Omit --inputs to use the source URLs given in that script. By default, results
are written beside compare_pools.py. The output can be redirected with
--output PATH. As in the main corpus analysis, ZL is version 3b and Takahashi
is IT2a. We split dots and commas, keep unambiguous alphabetic tokens within
P-family prose loci, and never join an n-gram across an uncertain or omitted
token, drawing break or line end. Uncertain comma spaces are split throughout
and do not break an n-gram. Formula results are contingent on that decision.

Each page is represented by unnormalized token counts; cosine is their dot
product divided by the product of their lengths. For TF–IDF, each token count
is multiplied by 1 + log(21/(1 + number of this quire's 20 pages with the
token)). The narrow boundary comparison uses the last two transcribed prose
lines on the verso and the first two on the recto. It counts common words
regardless of order. The two-line window is a descriptive choice. Line
lengths differ. Transcription agreement is not an independent textual witness.

pair-scores.csv lists all scores; target-ranks.csv reports ranks and ties;
shared-sequences.csv lists both members and locus IDs of shared strings.
These ranks describe this quire. The pairs overlap in their component pages,
so they are not independent observations. Two visually selected examples
cannot establish how all the text was composed. Local topic, rate of common
forms, layout, or the conditions in which the sheet was written could produce
the similarities.

Images and collation:
https://voynich.nu/q13/index.html#f78v
https://voynich.nu/q13/index.html#f76v
https://collections.library.yale.edu/catalog/2002046?child_oid=1006215
https://collections.library.yale.edu/catalog/2002046?child_oid=1006220
https://collections.library.yale.edu/catalog/2002046?child_oid=1006211
https://collections.library.yale.edu/catalog/2002046?child_oid=1006224
