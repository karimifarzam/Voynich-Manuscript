# A text with a known message reproduces the line-boundary contrast

Davide Caniatti’s public Voynichizer v21 includes a manuscript generated with a known key. Its plaintext was independently recovered byte for byte in this study. It provides an example of how far measures of adjacent words can take us when we already know whether a message exists. [Verifiable source and read-back](../../inputs/voynichizer/NOTICE.md) · [Protocol](../../research/protocols/published-generator.md)

All three texts share 204 usable panel names. The generator builds its own lines. These are comparisons across books with the same folio names, not line-by-line correspondences. The modern text encodes its message in page-level word counts while its arrangement model explicitly scores neighbouring glyphs. The author used the historical vocabulary and statistics to design it. This is an existence example on a single published fixture, not another historical source or a blind performance test on fresh training data.

| Page-shuffle-corrected mutual information, bits per pair | Generated | Manuscript ZL | Manuscript IT |
|---|---:|---:|---:|
| Within line, pooling all marks between neighbouring tokens | 0.1891 | 0.1976 | 0.1761 |
| Clear space alone | unavailable | 0.1678 | 0.1823 |
| Across a line break inside a paragraph | 0.0027 | −0.0055 | −0.0031 |

At the pooled within-line positions, the chance of a q opening rose by 24.58 percentage points following y in the fixture and by 20.92 and 20.31 points in the real editions. Across a line break the differences were −0.72, +1.80 and +1.61 points, respectively. There were 30,838 within-line pairs in the fixture. The fixture format does not mark drawings or uncertain spaces. Its pooled value is most directly comparable with the pooled manuscript rows. Confidence ranges in the table of results reflect resampling pages of each book, not varying the author’s random key. A negative shuffle-corrected value indicates sampling variation around zero.

The arrangement algorithm can recreate the observed order of magnitude of this particular statistic while the count-based channel carries a verifiable message. This rules out treating the aggregate contrast as proof of meaningless writing. It leaves open the origin and representational system of Beinecke MS 408, whether any historical key existed, and whether a particular 15th-century writer could have used the same mechanism. [Full counts, shuffles and intervals](published-generator-edges.csv) · [Modern model description](https://voynichizer.com/how.html)
