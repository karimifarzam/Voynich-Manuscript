# The message survives disturbing the page

Three independently seeded rearrangements of a modern manuscript erased its measured word-edge pattern. The author’s decoder still returned the same 608 bytes in each case. Each rearrangement shuffled whole words within each page of Voynichizer’s published known-message fixture. Between 34,504 and 34,567 of the book’s 34,974 token positions changed. Every page retained its word counts and every line retained its number of words. [Fixed protocol](../../../research/protocols/message-controls.md) · [Per-seed changes and input hashes](message-perturbations.csv)

| Intervention | Seeds | Pages with altered word inventories | Corrected within-line edge dependence (bits) | Difference in initial q after final y (percentage points) | Exact read-back |
|---|---|---:|---:|---:|---|
| Original | Reference | 0 | 0.1891 | +24.58 | Yes |
| Shuffle each page | 20261201–3 | 0 | −0.0007 to +0.0005 | +1.32 to +1.77 | 3 of 3 |
| Exchange two different words across pages | Same three | 2 | +0.1890 to +0.1891 | +24.57 to +24.59 | 3 of 3 |
| Shuffle the whole book | Same three | 207 | −0.0005 to +0.0002 | +0.07 to +0.28 | 0 of 3 |

The decoder recovered the exact UTF-8 bytes of the published plaintext in every successful trial, with SHA-256 `95dbacc866c2fe2643c9ccd7405030ea49051823f0cdd2c40cd1fca58960d7e6`. Each global shuffle altered the multiset of words on all 207 pages. Even after optimally reordering words inside each page, 26,542–26,659 token replacements would be needed to return these inventories to the originals. In these three runs the decoder returned exit code 1 and its explicit wrong-key/no-message diagnostic. The same key was used in every trial. The two-word exchanges demonstrate tolerance to small changes in counts. [Decoder receipts by input](message-readback.csv)

Statistical scoring used the 204 panels shared by the fixture and the two Voynich running-text editions (30,838 within-line pairs). The decoder read the entire book for every intervention. Edge dependence uses mutual information between the preceding word’s last EVA unit and the following word’s first, minus its average under 199 within-panel null shuffles. Small negative corrected estimates are possible at finite sample size. The q statistic compares the proportion of q-opening words after y against the proportion after another ending. It is pooled over panels, so some difference can remain from panel composition. Both within-line and same-paragraph line-wrap results, including raw mutual information and q bootstrap intervals, are available in the table. [Full edge scores](message-edges.csv) · [Scoring implementation](../published_generator.py)

This intervention identifies a distinction in one known mechanism. The public message can be recovered from many different arrangements of the same words on each page. The strong edge pattern arises from the original arrangement, while the decoder can read the message after that pattern falls to its shuffled baseline. Disturbing the page inventories heavily stops recovery with this decoder. This experiment cannot identify the mechanism of the historical Voynich manuscript, estimate the chance it contains plaintext, or establish that a small inventory change will always be tolerated.

## Reproduce the tables

Run these commands from the investigation repository root. The first requires the deposited inputs, Python and NumPy; it has no network or upstream-code dependency. It regenerates `message-edges.csv` and `message-perturbations.csv`.

```sh
python -B text-analysis/boundaries/message-controls/message_controls.py --output build/message-controls
```

The second independently reproduces `message-readback.csv`. Supply an existing local checkout of the exact upstream commit `4b1383c4320e7448e98f0d106bce4163374c4d7f` and install its decoder dependencies separately. The verifier checks each upstream file against the recorded Git blob IDs, stages only matching files under a temporary directory, invokes only the public decoder with the published test key, and compares every successful output byte for byte. Temporary manuscripts and recovered bytes are deleted when the check finishes. The original positive control must pass before the nine perturbations run. An unexpected error stops the check. The two scripts produce the same input SHA-256 for every intervention/seed. [Upstream licence and fixture provenance](../../../inputs/voynichizer/NOTICE.md) · [Pinned upstream source](https://github.com/AndreottiVIII/voynichizzatore/tree/4b1383c4320e7448e98f0d106bce4163374c4d7f)

```sh
python -B text-analysis/boundaries/message-controls/verify_decoder.py \
  --upstream /path/to/pinned-voynichizzatore --output build/message-controls --jobs 3
```

Recorded environment: CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 on Linux. The public code has no pinned numerical dependency versions. The three seeds are deterministic repetitions on a single source book.
