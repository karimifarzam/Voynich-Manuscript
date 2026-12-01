Isolated signs and possible medieval abbreviation conventions

Input and execution
Supply the same ZL3b-n.txt and IT2a-n.txt versions listed in the corpus README.
The script checks their SHA-256 hashes. Run with Python 3.10 or later.
  python compare_signs.py INPUT_DIR OUTPUT_DIR

circle.csv tabulates the second ring from the outside, locus f57v.3. The four
groups are aligned from the start bar in the transcription, taking 17 entries
per quarter. ZL gives 68 entries. IT has a trailing n after the 68th position.
Unknowns, rare-sign numbers, the alternative [d:j] and capital I are retained
exactly. Comparing the sequences establishes repeated position. It supplies
no sound values or astronomical units. The fourfold feature had already been
described in the folio catalogue. https://voynich.nu/q08/index.html#f57v

margin-lists.csv transcribes the 26 marginal signs beside lines on f49v, the
34 short signs of the second column of f66r, and the nine markers on f76r.
The first column's longer forms on f66r have a different layout and were
excluded. In ZL the six signs in rows 9–14 of f49v recur in rows 16–21.
IT leaves the third and sixth sign of each of those runs unidentified.
Later numerals in the far left margin of f49v are excluded.

cross-list-runs.csv shows the longest exact, consecutive alignment between
each pair of these three lists and the f57v ring. Unknown tokens never match.
Special and alternative annotations must match verbatim. Blocks are read in
the order of the edition, with no wrap across the circular start bar. This
is a narrow test of a common sequence used in ordinary order on both pages.
No such three-item block appears. Those pages might still draw on parts of a
common sign inventory, use different starts, or encode different things.

sign-positions.csv counts all occurrences of EVA y or q in running paragraph
text, separately in each edition. Drawing gaps and spaces, including uncertain
ones, break tokens. After removing layout comments, only purely lower-case
letter tokens remain. Multi-character EVA spellings such as ch are not phonetic
values. A singleton y is excluded from percentage comparisons about which end
of longer tokens it occupies. q_followed_by_o counts qo at any token position.
