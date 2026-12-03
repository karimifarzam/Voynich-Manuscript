Rare labels across illustrations

Two strings recur in very different settings. Each is present exactly twice among clean tokens in each edition of the full manuscript. Both occurrences are independently transcribed as the same complete one-token label locus.

okolo — f80r.4, scan 145, in the upper row near a crowned standing figure; f99r.12, scan 175, at Petersen fragment 77, the brown tapering tuft in the second row. The immediate visual referents differ. The next label in the f80r transcription is okary in ZL and okory in IT. A proposed link based on a neighboring pair of identical strings therefore fails the second transcription, and the neighboring loci on f99r span a row break.

otolor — f67r2.62, scan 121, alongside one of the twelve moon-like faces in the interior ring of the right-hand wheel; f77v.4, scan 140, inside the right-hand channel between figures in the upper tub-and-tube drawing. In ZL a neighboring tub label, olkeedal at f77v.3, also matches f57v.8, but IT has olkchdal at the latter locus. That tempting additional bridge depends on a particular transcription.

For comparison, both editions read the twice-occurring otaraldy at f72r1.8 (red Taurus, outer band, approximately 3:30) and f72r2.7 (Gemini, second ring, approximately 10:00). Both locations accompany star-bearing figures, while many neighboring figures with stars bear other labels. This supplies a same-context example and rules against a fixed clock-position gloss. The two panels share a leaf and offer no independent evidence of meaning.

A possible function for these strings is as reusable descriptors. A literal object-name-only reading of okolo would require a demonstrable reason the same name attaches to a figure and a root fragment. The useful test for any proposed descriptor is to specify a visible attribute or relation before inspecting the next data, have observers score the drawings without captions, and test whether the proposed attribute predicts the same form better than other figures/fragments in the same rows. A control hit rate equal to or higher than the target defeats that visual prediction. With only two occurrences, these examples provide an adverse test for literal readings and cannot identify a specific positive gloss. Unmarked relation, polysemy, indexing, scribal reuse and shared visual code remain alternatives.

Sampling and controls

compare-labels.py reads two checksum-verified EVA editions and applies the same editorial handling as the main corpus analysis. Tokens must have at least four lowercase ASCII letters, excluding uncertain signs and alternatives. The manuscript-wide count includes text, circular and radial writing and labels. A label locus must contain exactly one clean token, with any uncertainty in adjacent extra material disqualifying it. A token associated with a drawing is not guaranteed to name the nearest shape. Section, locus class and numbering refer to the IVTFF editions. IT supplies less cosmological text than ZL, especially for the rosettes, which limits cross-edition claims there.

The CSV lists all forms with just two clean occurrences on different panels, each as a one-token label. An edition-specific line can fail in the other edition. The comparison covers all panel pairs, including different panels on a common physical leaf. For the control, the statistic is the total number of those forms whose occurrences fall in two different illustration sections. In each simulation, redistribute the observed number of label positions among clean tokens inside each combination of panel, two-character EVA prefix and exact length. The procedure preserves all token counts, manuscript positions used as the sampling frame, and membership in sections. It asks whether the observed manuscript-wide number of cross-section repeats is unusual if label status is exchangeable within those groups. It cannot establish meaning for an individual selected pair, or detect a mechanism it conditions away. The three editions/spacing policies are sensitivity checks, not independent experiments.

The ZL split-spacing analysis counted 3 cross-section pairs against a mean of 1.98 under 10,000 shuffles (upper tail 0.240); ZL joining uncertain spaces counted 3 against 1.54 (0.139); IT counted 3 against 2.57 (0.515). The label data establish the individual recurrences. This control finds no persuasive excess of such rare bridges.

Images and folio catalogues
f80r https://collections.library.yale.edu/catalog/2002046?child_oid=1006218 and https://voynich.nu/q13/index.html#f80r
f99r https://collections.library.yale.edu/catalog/2002046?child_oid=1006246 and https://voynich.nu/q19/index.html#f99r
f67r2 https://collections.library.yale.edu/catalog/2002046?child_oid=1006194 and https://voynich.nu/q09/index.html#f67r2
f77v https://collections.library.yale.edu/catalog/2002046?child_oid=1006213 and https://voynich.nu/q13/index.html#f77v
Zodiac pair https://collections.library.yale.edu/catalog/2002046?child_oid=1006203 and https://voynich.nu/q11/index.html#f72r1

Run python compare-labels.py for online use, or supply --inputs DIRECTORY containing ZL3b-n.txt and IT2a-n.txt. The script uses the main text-analysis/corpus/analyze.py reader. Repeated runs use the same random seed. In doubletons.csv (a doubleton is a form occurring twice) visual notes refer only to images checked for this comparison.
