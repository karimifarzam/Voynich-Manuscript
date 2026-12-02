# The Garden and the Stars

[Download the Astra edition (PDF)](voynich-astra.pdf) · [Look up a folio or reading form](page-index.csv) · [Compare both editions](../README.md)

Astra imagines a medieval reader handing this book to a companion. A daughter remembers a name, a gardener notices where a leaf joins its stalk, a child interrupts the telling of the Exodus. The English takes a Hebrew or Aramaic Kabbalistic milieu as its premise. The images and the arrangement of the writing constrain the composition. The people, dialogue, rites and words of the English are literary inventions. The Voynich script remains undeciphered.

The 248-page reader places all 227 surviving manuscript panels beside their imagined English. Fourteen full-foldout photographs preserve the larger layouts. Each folio has a bookmark, a note describing visible details, and links to Yale and the corresponding public facsimile scan. The five binding and flyleaf photographs have object notes. [Image and panel register](../../interpretation/reader/README.md) · [Source of the facsimile](../../facsimile/README.md)

[![Folio f78v alongside its imagined English scene and the visible fold evidence](preview.png)](voynich-astra.pdf#page=156)

## Where the shape of the writing matters

| Start here | What to look for | What to read in the English |
|---|---|---|
| **f78v → f81r** | Two drawn lines meet across the fold of the original sheet. The current binding separates the two faces. | A question travels down the spring and receives an answer across the crease. The scene starts on f78r. Use **Continue scene** to follow it in the PDF. Only the join between f78v and f81r is physically documented. [Study of the bifolium](../../interpretation/baths-text/README.md) |
| **f79r → f79v** and **f82v → f83r** | Cup-like enclosures lead into a scene with animal forms in the first pair. Arches and groups of people recur in the second. | Two separate stories. A daughter recovers her father's household name. A visitor finds a place at supper by remembering a verse. The pairing and direction of each story are editorial choices. [Bathing folios](../../interpretation/reader/sections/biological.md) |
| **f65r**, **f71v**, **f102r1** | A plant portrait with a single inscription, a wheel with a pale ox, and plant parts arranged in rows invite different scales of reading. | A short plant caption, a two-sentence calendar station, and a shelf inventory. Each stands on its own. [Plant portraits](../../interpretation/reader/sections/herbal.md) · [Zodiac wheels](../../interpretation/reader/sections/zodiac.md) · [Vessels and plant parts](../../interpretation/reader/sections/pharmaceutical.md) |
| **f104r** and **f111r** | On f104r thirteen stars coincide with thirteen passage starts in both transcriptions. On f111r seventeen stars accompany only six starts in both. | On f104r, three independent short entries sample the marked page. On f111r, one speaker and a helper mend a curtain in a continuous scene. The relative degree of segmentation is observable. The subjects and English excerpt lengths are conjectural. [Star and passage counts](../../interpretation/baths-text/README.md) |
| **f66r** and **f116r** | Short forms sit beside prose and a reclining figure on f66r. On f116r the stars end partway down the page while prose continues. | The bedside account gives way to two lists. On the closing starred leaf two small instructions open into a longer domestic scene. [Text folios](../../interpretation/reader/sections/text.md) · [Starred folios](../../interpretation/reader/sections/stars.md) |

The paper image and the English are paired at the panel level. A short saying can represent one possible kind of entry on a much longer folio. Names such as the Shekhinah and the Jewish month names come from the historical premise of the exercise. The notes on each page identify what is visible. [Historical parallels behind both editions](../README.md#historical-ideas-behind-the-readings)

## Rebuild

From the repository root, run the following commands. The PDF uses the included versions of Inter and Source Serif 4. The source photographs, corrected foldout crops and panel register are shared with the first edition.

```sh
python -m pip install -r publication/requirements.txt fonttools==4.61.1
python mystical-reading/astra/render.py
```

The [editable English passages](entries/) and [renderer](render.py) produce the PDF and page index. The build checks the coverage of the original facsimile, the presence of each passage and image note, the Yale and scan links and the folio bookmarks. The index records each reading's form and the order of the three imagined scene sequences.

[Design notes](design.md) · [Inter licence](fonts/inter/OFL.txt) · [Source Serif 4 licence](fonts/source-serif/OFL.txt)
