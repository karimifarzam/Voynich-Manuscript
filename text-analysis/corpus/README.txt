READING THE VOYNICH TRANSCRIPTION FILES

Scope
The inventory covers all 227 page or panel headers and 5,385 text loci in
René Zandbergen and Gabriel Landini's version 3b EVA transcription. It includes
all 102 surviving numbered leaves. Foldout panels can have separate records.
The unfolded Rosettes diagram has its own record, fRos. These counts use one
transcription only. A locus is a transcriber's unit such as a line or caption.
The primary and comparison transcriptions come from the same physical manuscript.

Data
The IVTFF catalogue and specification document the editions, illustration
classes, hand assignments, location codes and uncertainty conventions.
https://www.voynich.nu/transcr.html
https://www.voynich.nu/software/ivtt/IVTFF_format.pdf
https://www.voynich.nu/data/ZL3b-n.txt
https://www.voynich.nu/data/IT2a-n.txt
The program also checks an archived copy of these exact files.
https://github.com/noah-chelednik/voynich-data/tree/ecd4c8145524d90373535ea3d1617d8190dc8208/data_sources/cache

To reproduce
Run with Python 3.10 or later from the directory containing analyze.py.
    python analyze.py --output results
For offline use, place both source files together in a directory.
    python analyze.py --inputs source_directory --output results
The script checks byte-level SHA-256 hashes. No third-party packages are needed.

Counting rules
The main inventory treats both clear and doubtful spaces as breaks. It splits
at intruding drawings, removes metadata, then retains only tokens made entirely
of unannotated lowercase Latin letters. This conservative filter omits uncertain
readings, marked ligatures and uncommon glyphs even when an editorial reading
might be possible. Of 39,026 candidate tokens, 37,608 survive. Periods in the
source mark clear word spaces. Commas mark doubtful ones. A second run removes
commas and a third uses the Takahashi version 2a transcription. These runs test
sensitivity to editorial choices. They must not be added together. EVA letters
represent image shapes and have no agreed pronunciation. Token boundaries, too,
are editorial. The filter does not establish the medieval author's spelling.

panel-inventory.csv
One record per main-edition page or panel. The codes P, L, C and R denote
paragraph, label, circumferential and radial text. Currier A/B are statistical
classifications. Hand numbers follow Lisa Fagin Davis as reported in this file.
A blank indicates that the source does not assign a category; @ marks a mixed
hand. Quire codes are the source's letter codes, A for 1 through T for 20.
"Stars" and "pharmaceutical" are conventional illustration categories.
The most frequent forms column displays occurrence counts within that one panel.
All panels have at least one retained token.

held-out-predictions.csv
For each illustrated category pair, an entire numbered leaf is set aside,
including both sides and associated panels. Only paragraph text enters the model.
Each training leaf contributes its unit-length vector of word counts. The held-out
leaf is assigned to the category with the greater cosine similarity to the sum
of its training vectors. The model sees only token counts. A second analysis
holds out every leaf in the same quire together. Balanced accuracy is the mean
of the two class-specific success rates; an always-majority rule scores 50%.

In the main transcription, Currier A, Davis hand 1, paragraph vocabulary alone
classifies 42/47 herbal and 5/6 pharmaceutical leaves with whole-leaf holdout
(86.3% balanced accuracy). Quire holdout gives 43/47 and 4/6 (79.1%). The
latter result is unchanged when doubtful spaces are joined and when tested in
Takahashi. There are only six pharmaceutical leaves, spread across two quires.
In Currier B, hand 2, leaf holdout gives 10/10 herbal and 10/10 biological
(the tubs-and-figures section); 9/10 and 10/10 with doubtful spaces joined.
All ten biological leaves belong to the same quire. An out-of-quire biological
test cannot be run on this subset. Similarity could reflect book production,
register or layout as well as subject. These are exploratory comparisons.
Closely related leaves and a second transcription of the same codex do not
constitute independent historical documents.

fragment-label-matches.csv and fragment-label-test.csv
We tested a proposed reading practice: treating a plant-fragment caption as an
ingredient word to look up verbatim in that panel's paragraphs. Lf identifies
plant-fragment captions; container captions were excluded. Each occurrence of
a fully readable, one-token caption counts once. Each eligible panel needs both
examples and prose. The outcome counts labels found anywhere in the same panel's
paragraphs. Within each numbered leaf we then reassigned entire paragraph bags
to its eligible panels in all possible orders, preserving leaf vocabulary and
counts of captions while breaking fine-scale placement. This asks a narrower
question than whether the captions tend to use vocabulary specific to a leaf.

There are 164 eligible captions across 15 panels on 6 leaves. Thirteen recur
on the same panel; permutations average 12, one-sided exact p = 0.375 (4,608
assignments). Takahashi gives 11/171 versus an expected 10.75, p = 0.594.
On f99r, okor, okeoly and dar each occur in a fragment caption and in the prose.
The aggregate comparison shows how often such coincidences can occur without
the caption selecting its particular panel. Inflection, spelling variation,
encoding, multiword names and cross-panel references stay outside this test.

zodiac-labels.csv
Across 12 zodiac panels the main edition records 299 zodiac-element loci (Lz).
Its 235 fully readable single-token captions have 203 distinct forms, of which
180 occur once. Takahashi gives 214 forms in 241 captions. This diversity rules
out treating every caption as one of 30 fixed spellings whose only purpose is
to give a day number, under the tested transcription. Variable encodings,
names, descriptions or combinations with dates remain open.

gallows.py and gallows-counts.csv
Nick Pelling reported on 29 November 2026 that the EVA sequence ch can follow
plain gallows (k, t, p, f) in Quire 20, but none of the four pedestalled forms
(ckh, cth, cph, cfh) in that sample.
https://ciphermysteries.com/2026/11/29/q20-gallows-behaviour-in-the-voynich-manuscript
Run "python gallows.py --output results"; this also accepts --inputs for offline
use. The script counts literal within-token occurrences in all IVTFF P loci.
Doubtful spaces and drawings break words. Ligature braces are unwrapped in this
test, and groups with unresolved readings or non-basic characters are omitted.
For 23 paragraph-bearing Quire 20 sides, the post-gallows counts in k, t, p, f
order are 283, 217, 307, 52 (ZL) and 290, 216, 314, 56 (IT). All four
pedestalled sequences occur zero times in both. Pelling's post itself prints
both 313 and 314 for pch. Beyond Q20, two locations with a pedestalled pattern
remain in ZL and six in IT. Both agree on f36v.5 and f84r.34. The apparent
sequence on f38r.4 spans a drawing break and is excluded. This is a positional
constraint under explicit transcription rules. Neither a sound value nor a
cipher operation follows from it.

Notes added December 1, 2026
Counts. The total of 39,026 candidate tokens treats every doubtful space as a
break. With doubtful spaces ignored the same file has 36,278 words.
Classifier. The herbal against pharmaceutical result within Currier A and
hand 1 may reflect a documented difference in spelling habit (the pair eo is
about five times commoner in the pharmaceutical pages) and does not by itself
show topical vocabulary.
Labels. Labels almost never begin with q, so the verbatim fragment-label
lookup was repeated with an initial q ignored: 16 of 164 found against 15.25
expected (p = 0.42). See text-analysis/boundaries/labels-without-q.csv.
Gallows. The absence of ch after a benched gallows is already implied by
published word templates, in which benches precede benched gallows.
research/AUDIT.md and research/KNOWLEDGE-BASE.md give sources.
