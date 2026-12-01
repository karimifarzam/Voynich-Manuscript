Ring order and the narrow column on f66r

There are 34 separately placed entries at IVTFF f66r.16–49. The second ring
from the outside on f57v has four reiterations of a 17-place sequence. Does
the narrow column copy that order twice? The two leaves are conjugate. The
comparison image rare-signs.png shows two individual correspondences in the
context of the original photographs.

Method. I treated each of the four ring quarters as a separately observed
17-place template. The same template, cyclic origin and direction had to be
used for both halves of the 34-entry column. Each score counts positional
identities, without reordering, skipping or reassigning signs. The comparison
tries 4 × 17 × 2 candidate alignments and records the maximum. An unreadable
or bracketed alternative can never match, even if the other side is also
uncertain. The extra trailing n in Takahashi lies beyond the 68 ring slots.
A second Zandbergen–Landini (ZL) run treats @169;v in the ring as compatible
with an isolated @169; on f66r. No other symbol equivalences were permitted.

Results. The best alignment matches 4 of 34 entries in both editions and
also 4 of 34 in the lenient ZL run. With 20,000 shuffled controls per run,
the number matching at least four entries after the same optimization was

                             All 34 shuffled     Same permutation in each half
ZL 3b strict                   19,259 / 20,000        18,566 / 20,000
ZL 3b, remove following v       19,574 / 20,000        19,117 / 20,000
IT 2a strict                    19,935 / 20,000        19,874 / 20,000

The first shuffle preserves glyph counts; the second preserves the complete
pairing between each slot in the first half and its partner in the second
half, as well as each half's inventory. Ring order stays intact throughout.
Selecting an alignment on the first half alone and then applying it unaltered
to the second gives 0/17 correct for both ZL runs and 2/17 for Takahashi.
The latter result occurs or is exceeded in 4,331/20,000 whole-column draws.
Ties during fitting are resolved in manuscript-quarter order, then forward
before backward, then by the lowest starting slot. The CSV records one
representative best alignment and all the margin loci it matches.

What follows. Direct transcription in ring order, cyclic shift included,
fails to explain the isolated column under these readings. Coincidence of
length and partial overlap in the sign inventories remain observations.
A new hypothesis permitting substitution, inserted signs or free reordering
would require other constraints and independent evidence.

Files and reproduction. ring.py gives the ring's within-page prediction and
rare-code inventory. compare_order.py performs the cross-leaf order test and
writes margin-order-test.csv. It needs NumPy (tested with 2.3.5), Python 3.10+
and ../../corpus/analyze.py. To reproduce, from this folder run

    python compare_order.py --inputs /directory/with/IT2a-n.txt-and-ZL3b-n.txt

The argument is a directory containing those two files. Omit --inputs to fetch
the files with hash verification. The fixed random seed is 20261130; 20,000
draws is the default. CSV upper-tail estimates use (count+1)/(20,000+1).

Transcription and source context:
https://voynich.nu/q08/index.html#f57v
https://voynich.nu/q08/index.html#f66r
