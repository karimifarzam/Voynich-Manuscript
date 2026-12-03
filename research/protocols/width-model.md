# Can the generator predict edges at independently measured ink gaps?

Locked 1 December 2026, 06:12 UTC, against `25bbf0c`. The original
wide-rectangle-bin miss is public and motivated this follow-up. The image
team had chosen six odd-quire faces and 103 prospective positions. No
accepted direct-width values or new model scores were inspected before this
design. The odd quires are a repeated benchmark; the amendment is a targeted
diagnosis, not a new blind historical sample.

## Frozen generation and evaluation

Replay the original even-quire fit, odd-quire blank layout, two transcriptions,
32 seeds 40861201–40861232 and the original fixed unit/spacing conventions.
Run the original layout-only and edge-and-width versions and an amendment
specified below. Do not condition on any real token from the test stream.
The independent ink measurements classify positions only after generating.
A position without an aligned original editorial rectangle is still eligible
for direct evaluation if the original generator produced words in both slots.

Join every image roster row to the exact IT page, locus and zero-based index
of the right word. Require consistency with the corpus's clean ordinary-space
neighbours. Keep the frozen roster and visual decisions as the coverage
denominator. Report rejected/ambiguous or otherwise ineligible items and
whether retained slots have aligned editorial widths. Use accepted direct
measurements in line-pitch units: at most 0.25, above 0.25 through 0.50,
and above 0.50 line heights. These thresholds are fixed without consulting
the measured values. Retain even empty bins; report the full accepted set
too. Preserve face-level registration diagnostics. Compare physically
distinct kinds of width only through their stated units.

At each eligible pair compare the observed and freely generated y-ending /
q-opening indicator. Report pairs, observed and simulated event counts or
rates, all y-ending and q-opening marginal counts, and between-replica
intervals. A 95% paired whole-page bootstrap interval for real minus mean
simulated joint frequency needs at least 25 items and five independent page
units; it is descriptive with so few pages. Report the categorical edge
mutual information with the common within-page shuffled baseline only for
bins of at least 100 pairs on at least five panels. For direct ink, do not
treat a small unreported MI or an apparently consistent rare-event count as
a validation. Do not compare aggregate y→q counts with a controlled
association in the absence of evidence on marginal frequencies.

Publish identical-slot results grouped by original editorial rectangle band
for the registered subset. Also apply the existing bands to the larger set
of all measurable ordinary-space pairs anywhere on the same six IT faces and
to the full odd-quire benchmark in both editions, separately named. The
original global benchmark includes narrow separators when ZL has both.
Output per-page direct join audit or an equivalent inspectable slot table.

## Training-only adjustment

The base model backs sparse width-specific ending→opening cells towards the
same ending at all horizontal distances. If wide gaps have weaker real links,
a sparse table and its prior may inject spurious associations there. Fit the
same lexical and layout stages. In each of the original three width bands
mix the base conditional with a width/position opening distribution that
ignores the previous ending. That independent distribution has the original
eight-pseudo-observation backoff to role then register. For all other slots
use the original base rule. Estimate the weight on the base rule on grid
0.00, 0.05, ..., 1.00 via pooled predictive opening log loss in leave-one-
even-physical-quire-out folds. Only inner training validation uses real
previous endings. For the held-out odd pages, both components generate from
the previous simulated word. Use an identical tiny uniform numerical floor
on each candidate for training-only scoring. Prefer the smaller weight at
an exact tie. No odd-quire score, independent ink measurement, or choice of
best-fitting simulation seed may tune a parameter. Report weights, support,
loss and the full grid for both transcription editions.

Compute real training/test association by editorial width with a page-shuffle
correction, its uncertainty and the frozen model and revised model on the same
held-out layout. Attribute improvements to a change of mechanism without
claiming that a better fit of one statistic recovers the manuscript's method.
As a finite-sample control, randomise the training opening labels on the
widest-band transition observations *within page and separator*, retaining
marginal counts, lexical sampler and unaltered other positions. Rebuild both
the width-specific and across-width horizontal transition tables. Evaluate
the original procedure on odd pages with 8 independent such training
permutations and 4 free-running replicas each. This estimates what nominal
wide-gap association can survive sparse estimated cells, heterogeneous pages
and a prior learned on other distances when local wide-gap pairings have
been broken. It is a mechanism check, not a test of authorship. Report
sample sizes, masks, placebo intervals and any underpowered direct comparison.

For the direct measurement cohort, report overall and measurement-development
versus reserved-face strata separately. The phase concerns the measurement
procedure; all six faces are held out of language-model fitting. A locus
column containing the integer portion of its IVTFF identifier is joined
after prefixing the exact folio and dot.

Small-sample descriptive control: before any direct outcomes were supplied,
add the exact distribution of the joint y-ending/q-opening count when the two
binary labels are independent within each face, conditional on the observed
margins in the given direct bin. Convolve the per-face hypergeometric laws.
Publish its expectation and 95% count range, including point-mass cases
that carry no information about pairing. This does not override the MI gate.

## Exploratory addition after direct-band coverage was known

The frozen bins retained 0, 23 and 31 positions. At that point we added one
continuous analysis, before computing its scores or slopes. Keep the full
registered cohort, main mask and original 32 edge-and-width generator replicas.
Reuse the existing IT even-quire scoring function in `text-analysis/boundaries/line-width`
and its exact training junctions. It gives an ending/opening pair the smoothed
log2 ratio of its training count to the expected count under independent edge
margins. Training uses the pooled eligible junctions without splitting on
width. Evaluate observed pairs and each original free-running replica on the
same 54 ink-measured positions. No direct width enters generation or fitting.

Use one slope in bits per local line pitch. Center gaps and scores separately
within each writing line. Pool the sums of the within-line cross-products and
squared gap deviations before dividing. A negative slope means that pairings
with greater training enrichment occur at smaller ink gaps on that line.
Report each line, the full cohort and measurement-validation faces alone.
Include between-replica percentiles and a paired bootstrap that resamples all
lines of a face together, recomputes the pooled slope and its real-minus-model
difference, and reports its 2.5th and 97.5th percentiles (1,999 fixed-seed
resamples). With few faces these intervals describe leverage and variation.
Keep any singleton line in the coverage count but give it no slope weight.
This exploratory result supplements the frozen direct-bin analysis. Do not
select alternative scores, slopes, masks or cutoffs on these data.
