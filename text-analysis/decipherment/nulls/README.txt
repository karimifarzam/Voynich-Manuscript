Does initial EVA q behave like a freely inserted null?

We compared an observed form beginning qo with an observed form spelled identically after removing the first q, e.g. qokeedy and okeedy. “Base” refers to that written remainder. The test measures the left and right surroundings of the two spellings. It assigns no grammatical category, sound or plaintext value to q, o or y.

The primary comparison uses interior positions in ordinary paragraph lines (IVTFF P0). Both adjacent tokens must consist of lowercase, unambiguous EVA characters. No comparison crosses a line, a drawing or a marked physical gap. We keep bases of two or more characters. A matched set contains the exact same panel, base, ordinal position of the target token counted from the start of the physical line, and status as a paragraph-opening or subsequent line. Each set must contain at least one q form and one bare form. This largely removes variation attributable to the manuscript's sections, different word types, and line beginnings. It restricts the inference to clean interior text in matched sets.

Main result. In Zandbergen–Landini's edition with uncertain spaces split, 354/457 prefixed forms (77.5%) follow a token ending in EVA y. Among bare forms in the same matched sets, 181/432 (41.9%) do. Under the conditional shuffle, about 283.5 prefixed forms are expected after y. Takahashi gives 377/491 (76.8%) and 183/446 (41.0%). Joining uncertain spaces in ZL gives 76.3% and 41.0%. The percentages describe the samples; the shuffle preserves their matched-set composition.

For each of the two edges we use an omnibus statistic across all EVA characters, avoiding selection of a favorable letter for the test. The statistic sums squared departures of the q counts from their matched-set expectations, scaled by their hypergeometric variances; invariant categories are omitted. In each of 9,999 randomizations we reassign the observed number of q forms among the original positions within each set, using the same reassignment for the left and right statistics. The preceding edge was more extreme in the manuscript than in every primary randomization (Monte Carlo p=0.0001, two-edge adjusted 0.0002). The following edge did not distinguish these primary samples (unadjusted p=0.190 in ZL split and 0.934 in IT). This latter observation depends on the controls. Matching within the same physical line, which permits different ordinal positions, gave a following-edge signal in all versions. Nearby words can share morphology and the same-line windows can overlap. The left-edge finding persists with longer bases, disjoint three-token windows, and after excluding immediately repeated bases.

Examples surviving both transcriptions and both ZL spacing policies:
• f75r.38, third position: qokeedy [qokedy] qokedy; f75r.44, third position: sain [okedy] qokedy. The following token and base agree. The preceding word ends in y in the prefixed case and n in the other.
• f108v.50, sixth position: okeedy [qokeedy] checkhy; f108v.8, sixth position: okeedy [okeedy] chedal. Both target tokens follow exactly the same word. A rigid rule requiring q after a y-ending therefore fails.
• A tighter example carries a space ambiguity. ZL split and IT both read qokedy [qokedy] dal in f78r.7 and qokedy [okedy] dal in f78r.15, both at the fourth position. Joining the uncertain space after dal in the latter line gives dalor.

Interpretation. Initial q varies within closely matched settings and is strongly conditioned by the writing immediately to its left. Removing it would discard observable boundary information. A context-conditioned filler or spelling convention remains compatible with this result, as do meaningful alternatives or a copying rule. The experiment cannot decide whether q carries plaintext, whether it is removable during decryption, or whether a Copiale-like cipher was used.

To reproduce, run python q-prefix.py in this directory with NumPy installed. The script uses the checksum-verifying reader in ../../corpus/analyze.py. Add --inputs DIRECTORY for local ZL3b-n.txt and IT2a-n.txt files; --output DIRECTORY writes a separate result set. IT and ZL are alternative transcriptions of the same object, so their results are sensitivity checks.

Manuscript images: https://collections.library.yale.edu/catalog/2002046?child_oid=1006208 (f75r, supplied PDF p.135), https://collections.library.yale.edu/catalog/2002046?child_oid=1006214 (f78r, p.141), https://collections.library.yale.edu/catalog/2002046?child_oid=1006265 (f108v, p.194).

Earlier work and a 2026 comparison
Prescott Currier drew attention to dependencies across spaces. Sravana Reddy
and Kevin Knight (2011, section 5.2) tested whether the end of the previous
word predicts the beginning of the current word. Emma May Smith and Marco
Ponzi examined glyph pairs across word breaks in Cryptologia (2019).
The analysis in this folder compares a specific prefixed form to its exact
unprefixed counterpart under matching for panel, line position and paragraph
opening. The general existence of final-to-initial dependence is established
in prior scholarship.
https://aclanthology.org/W11-1511.pdf
https://doi.org/10.1080/01611194.2019.1596998

A self-posted October 1, 2026 paper under Matthew D. Schwartz’s name,
“How the Voynich Manuscript was written,” compares generative models on
held-out pages and reports that its reuse/copying model misses the strength
of the adjacent-word glyph coupling. The author labels the work preliminary
and says some AI-generated material is still being validated. Its inference
about a book designed to be looked at remains a proposal. Our q experiment
checks one boundary dependence and does not test the manuscript’s purpose.
https://bootloops.ai/voynich.pdf

Later result, December 1, 2026
The same question was taken further in text-analysis/boundaries/. With the kind of boundary
kept apart, a word opens with q 29.6% of the time after a neighbour ending in
y and 8.2% otherwise at clear spaces, 4.1% and 2.5% across a drawing, and
16.2% and 14.4% across a line break. Measured on the page, the dependence
fades as the gap widens and is gone at about two character widths. Holding
out each quire in turn, the left neighbour and the layout remove 0.100 of
0.922 bits per word. Caniatti and Claude reported the stop at line breaks and
drawings in an October 2026 preprint; the study here replicates it in public
and adds the measured distances. See text-analysis/boundaries/README.md.
https://voynichizer.com/research/Caniatti_Claude_2026_Voynich_writing_system_v1.pdf
