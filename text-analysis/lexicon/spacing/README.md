# Does an editorially disputed space look narrower between the same two signs?

On the three folio faces where Koen Gheuens’s published measurements permit a comparison, the ink gap at a disputed EVA `r→a` site was narrower than at every same-face ordinary `r→a` control. On **f101r, line 5**, the two sites are on the very same line. Gheuens measured 16.62 source pixels at the disputed cut and 20.14 at the ordinary one. In his reader study, 48.26% and 83.75%, respectively, chose “two words”. The manuscript supplies the marks. “Disputed” and “ordinary” describe modern editorial decisions. [Source survey](https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/results) · [Disputed c28](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c28.jpg) · [Ordinary c27](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c27.jpg)

## Published human measurements

The 47 `r→a` widths include 20 disputed sites, 17 ordinary in both editions and 10 joined in both. A disputed site has an uncertainty marker or different divisions in the Zandbergen–Landini (ZL) and Takahashi (IT) transcriptions. The explicit comparison is disputed against ordinary, preserving the same two adjacent signs. Within-face and within-leaf differences give equal weight to each face or leaf. The listed probabilities are exact two-sided conditional reference values under an exchangeable-label assumption. A single disputed site can have two ordinary controls, so comparisons in a row need not be independent. [Design locked before comparisons](protocol.md) · [Individual pair widths and votes](historical-matches.csv) · [Full counts](historical-summary.csv)

| Matching requirement | Strata | Narrower / tied / wider | Mean disputed minus ordinary, source pixels | Exact reference |
|---|---:|---:|---:|---:|
| Same face | 3 faces | 4 / 0 / 0 | −6.66 | 4/12 = .333 |
| Same leaf, either face | 5 leaves | 7 / 0 / 3 | −8.13 | 40/243 = .165 |
| Same hand and section, disjoint leaves | 6 pairs | 5 / 0 / 1 | −6.39 | 14/64 = .219 |
| Disjoint leaves after removing f31v.5 and rematching | 5 pairs | 3 / 0 / 2 | −0.46 | 28/32 = .875 |

The primary faces are f39v, f101r and f112r. Seventeen disputed sites and thirteen ordinary sites lack a same-face counterpart. On f39v the same disputed gap of 17.27 px is compared to 18.88 and 41.01 px. The wide second ordinary gap matters to the mean. On different faces of the same leaf the ordering can reverse. The clearest reversal here is f55v.9 at 16.12 px versus f55r.5 at 11.87. The f31v.5 variant has IT `ar.aiin` and retains `r→a`. Removing it leaves the same-face and same-leaf matches intact but changes the greedy disjoint-leaf matches. This supports a local tendency in a small selected set. Width alone does not establish an intended word division. [Measured rows](historical-matches.csv)

The earlier repository analysis linked the 47 measurements to survey votes and geometry. A separate study in this repository reports 772 matched comparisons using word-box distances. The present primary contrasts use measured ink at registered sites on the same face. [Previous width and vote analysis](../../boundaries/reader-spaces/README.md) · [Matched-pair box-distance study](../../boundaries/matched-pairs/README.md)

## An independent reading of the other survey photographs

The original survey gives reader votes for 16 additional sites under the headings `ol·chedy`, `s·aiin` and `dy·qo`. Their published human-width column is empty. Two separate AI readers marked left and right stroke edges on anonymous, unbracketed crops of all 16 and on 12 hash-selected benchmarks from the human-measured set. Both used a common writing-body height and could mark uncertainty or contact. Red marks on the margins establish the centre and writing band. They are part of the display and do not obscure the ink. The interval between two flanks is an observable separation even when both transcripts join the signs. Neither reader was a new human survey participant. [All endpoints and exclusions](fresh-sites.csv) · [Raw first ratings](reader-one.csv) · [Raw second ratings](reader-two.csv)

Fourteen of 16 original new targets and 11 of 12 benchmarks had accepted consensus widths. Ranking the 11 calibration widths against Gheuens’s original human measurements gave Spearman 0.781. At f58v.27 (c59) a faint intervening stroke made both readers uncertain. At f104r.2 (c61) both picked visible flanks but the estimates, 24.46 and 8.38 clip pixels, exceeded the agreement tolerance. The resulting missing `s→a` contrast matters because this was the sole same-face exact match available entirely within the 16 original items. Its published vote contrast remains measurable: 55.82% of readers chose two at c61, compared with 84.57% at c60. Neither disputed `y→q` has an ordinary survey counterpart on the same face. [Two-reader checks](checks.csv) · [Exact and rejected comparisons](fresh-matches.csv)

Both advertised ordinary `ol·chedy` controls on the candidate faces f78v and f81v read `ol.shedy` in both editions. Their actual junction is `l→sh`, whereas the disputed examples read `l→ch`. The same distinction occurs at the joined c53. On c58, ZL has `saiin` and IT `raiin`. We retained these readings explicitly. A separate, exploratory correction searched the directly adjacent rows already visible in the two ordinary-control photographs for an actual `ol.ch…` control. The locator saw the two neighbouring rows. The second AI reader saw only opaque-ID crops with four masking repeats. Both found separable flanks on both added controls. The corrected pairings cover two of the six disputed survey sites. Three other disputed sites lack an exact same-face control and the sixth lacks an accepted physical measurement. [Supplemental design and registration](adjacent-controls.md) · [Supplemental ratings one](reader-one-extra.csv) · [Supplemental ratings two](reader-two-extra.csv)

| Same `l→ch` on one face | Disputed gap in local row pitches | Ordinary gap in local row pitches | Difference |
|---|---:|---:|---:|
| f78v.22, c63 `ol,chedy` versus f78v.27, A78 `ol.chedy` | .259 | .535 | −.276 |
| f81v.6, c56 `ol,chedy` versus f81v.18, A81 `ol.cheky` | .238 | .332 | −.094 |

On f78v, IT joins the disputed site. On f81v, IT splits it. The first comparison preserves the complete letter sequence. The second preserves the flanking `l→ch` while the subsequent token differs. Both faces have attributed hand 2 in the biological section. The two differences have the same sign in displayed clip pixels, −11.39 and −3.35. The exact two-sided sign-flip reference is 2/4 = .5. The survey selected easily compared motifs, the human calibration is limited, and local projection peaks only approximate the staffless row pitch. These figures support two visible differences without establishing the function of a word or the scribe’s rule. [Source c54 with A78 on the row below](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c54.jpg) · [Source c55 with A81 on the row above](https://github.com/voynichtalk/spaces/blob/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips/c55.jpg)

## Reproduce and inspect

Numerical replay uses Python 3.10 or newer with the standard library. It reads the repository’s pinned transcriptions, the reader survey, the earlier 47-site crosswalk and the frozen endpoint and pitch tables. It writes five CSVs: `historical-matches.csv`, `historical-summary.csv`, `fresh-sites.csv`, `fresh-matches.csv` and `checks.csv`.

```sh
python text-analysis/lexicon/spacing/analyze.py --output /tmp/spacing-replay
```

For optional image audit, fetch the 28 original unannotated JPEGs at the pinned source commit and verify each against its SHA-256. Rebuilding the image sheets and local scales then runs offline with Pillow, NumPy and SciPy. Inspect the original unmarked c54 and c55 photographs for registration. The index gives native image coordinates and exact zero-based transcript indices are in `fresh-sites.csv`. Each anonymous 0–100 ruler spans the 281-pixel image displayed between x=20 and x=300. A recorded endpoint unit is (native crop width − 1)/100 clip pixels. The mean ink-flank span minus one clip pixel estimates blank columns. Local row pitch is half the distance between the neighbouring projection peaks above and below, passing the symmetry and strength checks implemented in `tiles.py`. The human survey pixel unit comes from a different rendering. [Image checksums and crop origins](image-index.csv) · [Supplementary image coordinates](extra-index.csv)

```sh
python text-analysis/lexicon/spacing/fetch.py --output /tmp/spacing-input/clips.zip
python text-analysis/lexicon/spacing/tiles.py --images /tmp/spacing-input/clips.zip --output /tmp/spacing-tiles
python text-analysis/lexicon/spacing/tiles.py --images /tmp/spacing-input/clips.zip --output /tmp/spacing-extra --extras
cmp /tmp/spacing-tiles/image-index.csv text-analysis/lexicon/spacing/image-index.csv
cmp /tmp/spacing-extra/image-index.csv text-analysis/lexicon/spacing/extra-index.csv
```

Koen Gheuens (Voynich Talk) published the item data and methods under CC BY 4.0 in the results directory of commit `895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf`. He identifies the source images as details of Beinecke MS 408, Beinecke Rare Book and Manuscript Library, Yale University. The survey clip JPEGs sit separately in `docs/clips/`. This study’s distribution contains endpoint numbers, crop instructions and checksums; the optional fetch obtains the original photographs directly from the pinned host. [Dataset attribution and license](../../../inputs/reader-spaces/NOTICE.md) · [Pinned photographs](https://github.com/voynichtalk/spaces/tree/895307e3c8d5fbb5ccb3fe18e0bfc1f73174afbf/docs/clips) · [Yale manuscript record](https://collections.library.yale.edu/catalog/2002046)
