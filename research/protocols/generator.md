# Can a word generator reproduce the page-boundary results?

Protocol recorded 1 December 2026 at 05:51 UTC, against repository commit
`06cc8c2`, before fitting or scoring this experiment. The earlier full-corpus
boundary results motivated and informed this design. The odd quires have
already appeared in those descriptive studies.

## Inputs and split

Fit separately on every available even-numbered quire of each verified IVTFF
edition, and evaluate on every odd-numbered quire. Entire folios and their
foldouts consequently stay together. Use ordinary paragraph loci P0/P1 and
the eight label classes in registers.py. Supply an unlettered copy of the
test page structure: locus types and order, slot counts, paragraph markers,
separators, the mask of editorial uncertainty, and coarse gap widths. Obtain
widths by the existing alignment to the third-party word rectangles before
blinding; use the resulting numeric width or missing value only. Do not give
the generator held-out letters, lengths, coordinates within words, page
vocabulary, Currier classes, hand IDs, label referents or topic. Non-target
loci interrupt the paragraph bridges in the existing adjacency scorer.
Unknown readings stay masked; start a fresh horizontal context after them.

## Procedure fixed before testing

1. Generate the first EVA unit of each clean slot using training counts.
   Every version distinguishes labels from paragraph writing, paragraph and
   continuation starts, clear and doubtful spaces, and drawings. Select the
   full word from the corresponding training register with that opening,
   matching the right edge of the slot (ordinary, before drawing, line end
   or paragraph end) where supported. Back off to globally attested words
   with that opening. The model can never invent a spelling.
2. Compare three versions. **Layout only** has no access to any neighbouring
   generated sign. **Edge** adds the previously generated ending separately
   for clear and doubtful spaces, and the previous line's generated opening
   for successive continuation starts. **Edge and width** additionally
   refines the in-line transition by the supplied rectangle gap (up to 3,
   6–9, or at least 12 pixels, limited to the physical analysis's −6 to 30
   range). Where no width is available use the simpler transition. End all
   horizontal dependence at a drawing, uncertain slot, paragraph or line
   break. Use global/position counts to smooth sparse categories with eight
   pseudo-observations at each refinement. All word and transition counts
   come exclusively from the training quires. All models use pooled label
   types when deciding their openings; none sees the label's object.
3. Run 32 independent simulated copies of the entire odd-quire layout per
   version and edition with recorded deterministic seeds. Report the mean
   and central 95% predictive interval over simulated copies. These intervals
   describe simulation variation conditional on the fitted model and supplied
   layouts, not uncertainty over historical authors or manuscripts.
4. Primary comparisons use the original common.edge_rows / common.coupling
   definition: information between adjacent edge units minus the mean after
   shuffling openings within page and boundary kind (16 shuffles per score;
   omit classes with fewer than 100 pairs). Report all five boundary classes
   where the edition permits. Score the same excess on measured ordinary
   spaces in the three width bands. Report line-opening repeats relative to
   the exact expected number after permuting within each paragraph, following
   the exclusions and grouping in registers.line_starts. Score the initial
   q share among o+gallows labels (registers.ELIGIBLE). Score the share of
   distinct paragraph word types occurring once and the fraction of paragraph
   tokens absent from all eligible training words. Also record unseen and
   exact-match rates for first clean label-slot words against their actual
   held-out positions. Compare spelling matches with the within-page,
   within-label-kind random-assignment expectation. The lettering is revealed
   only to score completed replicas. Provide one reproducible side-by-side
   real/generated excerpt with its locus, chosen by a prespecified structural
   rule: first held-out P0 line with at least eight uninterrupted clean slots.
5. A feature is reproduced in magnitude only if the real held-out value lies
   within the simulation interval. Also report which version is closer and
   whether the qualitative order of the gap effects is recovered. A decrease
   in discrepancy is useful even if it misses the magnitude criterion.
   Explicitly report novel-word and object-choice failures. A generator built
   to reproduce pairs cannot establish what produced the manuscript.
6. Verification uses a planted two-opening experiment on artificial pages
   with novel page IDs. Plant a strong dependence only across a clear space
   (85% vs 15% conditional probabilities), with unrelated endings; also
   run an independent-opening control. Fit on a separate artificial sample,
   generate from the blank test skeleton with the same code, and report
   observed, generated and ablated information over multiple realisations.
   Use at least 2,000 eligible junctions per artificial split and 32 replicas.
   Verify that replacing every held-out token with a dummy spelling or
   changing the hidden spellings while retaining the layout cannot change
   a generated replica. No image-derived gap or text-box input uses simulated
   words during evaluation.
