# The four short captions that read `okol`

**The same four-sign spelling is visible beside two figures and in two rows of plant fragments.** Both transcriptions read each entire caption as EVA `okol`. On the Sagittarius page it accompanies one of the surrounding figures. Its position gives no reason to call it the name of the central archer. [Sign-by-sign comparison results](../connections/) · [ZL transcription](../../../inputs/transcriptions/ZL3b-n.txt) · [IT transcription](../../../inputs/transcriptions/IT2a-n.txt)

![Four marked details show the same written form alongside the upper-left zodiac figure, near the mended tear of the pool page, and between green plant fragments on two folios.](four-captions.jpg)

| Locus | Where to look on the user’s scan | Full image |
|---|---|---|
| f73v.1 | PDF p. 134. The first of the four star-holding figures above the main rings, approximately eleven o’clock. The faded word lies to the right of the leftmost figure’s body, near the bent thigh. | [Yale, MS 408, f73v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006207) |
| f82v.44 | PDF p. 150. Bottom pool, immediately above the old stitching holes. The word sits between the green outer arch and the rightmost figure, who lifts an arm toward a forked green tube. IVTFF classifies it as a figure label. Nearby arches and tubes also have captions. | [Yale, f82v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006223) |
| f88r.15 | PDF p. 161. In the middle row, between the narrow green scalloped form and the pale two-pronged collar of the neighboring root. There is a further `okol` in the second line of prose below this row, f88r.19, seventh word in both transcriptions. | [Yale, f88r](https://collections.library.yale.edu/catalog/2002046?child_oid=1037112) |
| f101v.10 | PDF p. **179**, the separately photographed part of the foldout. First caption in the second row, above and to the right of the broad curled green leaf, between that leaf and the smaller serrated leaves to its right. | [Yale, f101v, relevant partial view](https://collections.library.yale.edu/catalog/2002046?child_oid=1006250) |

In the plant rows the words float in the available space. The photographs establish their placement more securely than their precise referents. The plate uses publicly available Yale images cropped without changing the writing. The rectangles mark the text, rather than an inferred connection to a particular object.

## How common is the spelling?

| Exact clean-token measure | ZL | IT |
|---|---:|---:|
| Tokens of `okol` / all clean tokens | 77 / 37,608 | 82 / 37,759 |
| Distinct panels / distinct loci containing `okol` | 61 / 76 | 63 / 81 |
| Frequency rank among distinct spellings, with ties | 82nd of 7,457 | 74th of 8,026 |
| Tokens in conventional paragraphs (P0) | 61 | 67 |
| Tokens in any label, including multiword labels | 7 | 5 |

The agreed additional plant-label occurrence **f89r2.10** reads **`okol.shol.dy`** in both editions. It was correctly left out of the whole-single-word-caption comparison. ZL also has exact label tokens at f67v1.5 and f102v2.7. A further ZL prose reading on f78v.22 is uncertain (`[o:y]kol`) and excluded from these counts. Across the concordance’s eight broad section types, both editions have at least one occurrence in each. These numbers describe two readings of the same manuscript. The glyphs do not give a pronunciation. [Folio 89 foldout, left-hand plant panel](https://collections.library.yale.edu/catalog/2002046?child_oid=1006233) · [Concordance and occurrence definitions](../../../text-analysis/lexicon/INDEX.md)

One test of a **visual descriptor** would specify just one visible property in advance, mask the writing, and ask independent readers to score every eligible figure and plant fragment for that property. Commit to how labels are assigned to the adjacent objects, how ties are handled, and what counts as a miss. Compare the prediction on reserved folios against other labels matched for frequency and section. Discovery of the four labels has already used these four pages, so they cannot serve as independent confirmations. The prose occurrences would require a separate grammatical or contextual test. Their distribution leaves open ordinary vocabulary, a category or attribute, and spellings that served more than one purpose.

From the repository root, `python text-analysis/lexicon/query.py --help` describes the concordance interface. In Python, the frequency and scope totals can also be checked directly.

~~~python
from lexicon.index import connect

db = connect()
for edition in ("ZL", "IT"):
    print(tuple(db.execute(
        "SELECT occurrences, panels, loci FROM words WHERE edition=? AND word='okol'",
        (edition,),
    ).fetchone()))
    for row in db.execute(
        "SELECT locus, slot, kind FROM occurrences "
        "WHERE edition=? AND word='okol' AND clean=1 AND register='label' "
        "ORDER BY edition_position", (edition,),
    ):
        print(tuple(row))
~~~
