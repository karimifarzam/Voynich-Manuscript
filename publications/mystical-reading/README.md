# The Voynich Manuscript · Imagined mystical readings

Choose any of the three illustrated PDFs. The first two follow the same surviving manuscript in the same 248 pages, so the same page number opens the same folio in either edition. *The Six Gates* is paged differently.

| Edition | What you’ll find | Download and browse |
|---|---|---|
| **An imagined mystical reading** | A folio-by-folio reconstruction of a possible handbook. The prose explores what a plant, an arrangement of vessels or a circle of figures might teach its reader. | [First edition PDF](voynich-imagined-mystical-reading.pdf) · [Folio index](page-index.csv) |
| **The Garden and the Stars · Astra** | A mystic’s notebook for a companion. Connected drawings become scenes, plant profiles and zodiac stations stand alone, and marked sections can become a list, a saying or a longer account. | [Astra edition PDF](astra/voynich-astra.pdf) · [Reading guide](astra/README.md) · [Folio index](astra/page-index.csv) |
| **The Six Gates** | A third reading, written independently of the other two. It sets 2,076 pieces of English beside all 209 scans on 302 sheets. It is conjecture, not a translation. | [Six Gates PDF](six-gates/six-gates.pdf) · [Method and files](six-gates/README.md) · [Scan index](six-gates/pages.csv) |

**What might this book say if it were written in Hebrew or Aramaic by people working in a Kabbalistic tradition?** The English passages are original conjectures written under that premise. Each responds to the image, the placement of the writing or nearby folios. The Voynich script remains undeciphered. Names and actions supplied in the imagined text belong to this edition.

The PDF pairs **227 surviving manuscript panels** with distinct English passages. It covers all **209 scans in the supplied public facsimile**, including five photos of bindings and flyleaves, which have surface notes. Fourteen full-spread views preserve the layouts of shared photos. Select a folio in the bookmarks or use the PDF’s clickable contents. The source links under each photograph open the Yale record and corresponding facsimile scan. The Cancer panel uses the opened Yale photograph, and f101v combines both exposures. [Facsimile and Yale provenance](../../inputs/facsimile/README.md) · [Panel and image register](../../folios/reader/README.md)

Each panel includes a short note describing what is visible. The passages for writing-only pages draw on layout and nearby imagery and have fewer visual constraints on their subject. The numbered gaps in the index reflect the surviving corpus. [The missing leaves](../../folios/losses/README.md)

## Historical ideas behind the readings

| Where to look | What supplied the vocabulary |
|---|---|
| Plants and vessels | Medieval Jewish texts compare plant growth, fragrance and the transmission of blessing. Botanical features on these pages suggest what an imagined instruction about recognizing or keeping a plant part would say. [Plant growth and Sukkot](../../interpretation/sukkot/plant-growth.md) · [Myrtle and hyssop](../../interpretation/bridal-plants/myrtle-hyssop.md) |
| Pools and connected waters | In *Zohar* III 97b–98b a bride and her attendants immerse at a fragrant spring before the bride is adorned. Other Kabbalistic sources use flowing water and channels to describe how divine influence reaches the world. The passages here use both images. [Water, the Shekhinah and the bride](../../interpretation/feminine/kabbalah.md) · [What is visible on the 19 bathing faces](../../interpretation/mandaean-origin/scenes/README.md) |
| Concentric diagrams and zodiac wheels | The zodiac gives a recognizable sequence of animals and people. *Sefer ha-Razim* supplies a historical example of organizing ritual knowledge by celestial region, while Kabbalistic texts describe the ordering and passage of divine influence. [Celestial regions and divisions](../../interpretation/sefer-ha-razim/README.md) · [Kabbalistic diagrams](../../interpretation/jewish-mysticism/README.md) |
| Short entries marked by stars | The stars in the margin distinguish groups of writing. The English treats some groups as brief prayers, observations or household instructions, corresponding to the imagined handbook’s earlier themes. [Page structure](../../folios/reader/sections/stars.md) |

## Rebuild the first edition

Install the [publication dependencies](../source/requirements.txt) and the DejaVu Sans and Serif fonts, then run from the repository root.

```sh
python -m pip install -r publications/source/requirements.txt
python publications/mystical-reading/build.py
```

The build reads the editable passages in [entries](entries/) and the public facsimile included in the repository. It writes the PDF and page index and checks that every indexed panel has its image, passage, note, bookmark and source links.
