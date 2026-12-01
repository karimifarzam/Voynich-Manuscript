# The Voynich Manuscript research notebook

This project tests what can be learned from the layout, pictures and writing of Yale’s Beinecke MS 408. The main script still lacks a generally accepted reading. The repository holds the 209-scan facsimile, two transcriptions, a sourced knowledge base current to **1 December 2026**, research reports and an illustrated interpretation of every surviving panel.

**[What the manuscript may have been for](interpretation/README.md).** The [259-page illustrated reading atlas](interpretation/reader-atlas.pdf) gives a proposed use and a competing reading for every surviving catalogue panel. Explore [each local passage](interpretation/reader/README.md), [written signs](interpretation/signs/CATALOG.md) and [45 pictorial motifs](interpretation/motifs/README.md). The [illustrated gallery of all 28 missing sides](interpretation/reconstructions/missing-leaves.pdf) traces each conjecture to the remaining leaves and identifies its invented text. [Evidence for each gap](interpretation/losses/README.md) · [Historical manuscript comparisons](interpretation/comparisons/README.md)

**[Three explanations for the manuscript and why its writing is unreadable](interpretation/ranking/README.md)**. A practical health handbook leads an illustrated book of natural philosophy and a book with largely generated text. The [same-volume historical comparisons](interpretation/ranking/comparators/README.md) and [word-recurrence test](interpretation/ranking/test/README.md) show what the evidence can distinguish.

**[Was it a Flood book, a purification manual, or a concealed book of magic?](interpretation/purpose/README.md)** Compare all three with a 1443 handbook that explicitly connects the Moon and bathing, two illustrated Hebrew manuscripts, a fourteenth-century ark plan, and an actual hidden seal. A [two-transcription test](interpretation/purpose/test/README.md) checks where picture labels recur in their page’s prose.

**[Bridal henna, myrtle, hyssop, rue and the Zohar’s rose](interpretation/bridal-plants/README.md).** Compare a 1243 henna agreement, a painted Jewish wedding and a medieval picture of hyssop in use with all 19 illustrated Voynich bathing faces. [Source pictures](interpretation/bridal-plants/images.md) · [Six enlarged Voynich details](interpretation/bridal-plants/figures/figures.jpg)

**[Could the plants, women and stars encode Kabbalistic correspondences?](interpretation/sukkot/README.md)** Compare the six jets on f83r with a specific passage in the *Bahir*, inspect the Four Species against all 129 herbal panels, and follow the same spelling from a zodiac figure to a bathing figure and two plant fragments. [Water diagrams](interpretation/sukkot/water/README.md) · [Hebrew plant-name test](interpretation/sukkot/names/README.md)

**[Do the twenty-four bridal ornaments appear in the Voynich?](interpretation/bridal-ornaments/README.md)** Compare the spring bath and the sacred pitcher with a genuine set of [24 star inscriptions](interpretation/bridal-ornaments/counts/README.md), the suggested Hebrew names and a 24-letter prayer.

**[Could the bathers be the divine bride and her attendants?](interpretation/feminine/README.md)** A *Zohar* passage attested around 1400 describes their group immersion. Compare it with Mandaean figures and rites, [gestures across 19 Voynich faces](interpretation/feminine/pools/README.md) and [ten paired inscriptions on f75v](interpretation/feminine/test/README.md).

**[Why so many bathing women?](interpretation/baths-text/dimperio/README.md)** Check D’Imperio’s 230-figure inventory against three medieval Jewish witnesses and a named therapeutic bath. Compare the paired green forms on f83v with the plant on f90r1.

**[Rainer Hannig’s proposed Hebrew reading, checked](interpretation/hannig/README.md).** Read the original farmer passage, test the four proposed credits against the first-page layout, and follow Hannig’s “times” to two further folios. [Three-transcription comparison](interpretation/hannig/opening/README.md) · [Hebrew verb-prefix test](interpretation/hannig/test/README.md)

**[The Guardian’s Jewish-physician claim, checked](interpretation/skinner-claim/README.md).** Compare Stephen Skinner’s 2017 account with a documented mikveh, a named Italian thermal bath and a Hebrew herbal with identifiable links between drawings and entries. [Plant-heading experiment](interpretation/skinner-claim/headings/README.md)

**[Kabbalah and Jewish esoteric practice](interpretation/jewish-mysticism/README.md).** Compare the Brescia tree with the Voynich Rosettes, trace how practitioners made names from Scripture, and see how far a single letter assignment reaches across adjacent Voynich captions. [Visual comparison](interpretation/jewish-mysticism/diagrams/README.md) · [Seventy-two names against the diagram captions](interpretation/jewish-mysticism/names/README.md)

**[Astromagia and medieval ciphers](interpretation/astromagia-ciphers/README.md).** Compare a 1426 alchemical notebook that enciphers a zodiac sign, Jewish and Mandaean ritual writing, and three deciphered passages from Fontana. [Original cipher and Virgo folios](interpretation/astromagia-ciphers/comparison/README.md) · [What changes when readers disagree on a space](interpretation/astromagia-ciphers/spacing/README.md)

**[Sepher Ha-Razim and the Voynich Manuscript](interpretation/sefer-ha-razim/README.md).** Compare a medieval book of ritual practice with the Voynich bathing scenes, twelve-part wheel and zodiac labels. The [twelve monthly names](interpretation/sefer-ha-razim/month-names/README.md), [three bathing panels](interpretation/sefer-ha-razim/visual/README.md) and [illustrated historical witnesses](interpretation/sefer-ha-razim/witnesses.md) show which comparisons held up.

**[The Pleiades, the Flood and the guarded books](interpretation/pleiades/README.md).** Read the Coptic, Hebrew, Mandaic, Syriac and medieval European parallels beside the actual Voynich folios. The [image comparison](interpretation/pleiades/images/README.md), [two-edition label search](interpretation/pleiades/text/README.md) and [cluster measurements](interpretation/pleiades/geometry/README.md) test how much of each proposed reading survives contact with the page.

**[Explore the word atlas and association database](lexicon/README.md).** Across the two readings, 2,401 to 2,499 distinct clean spellings recur when doubtful spaces are split. The offline explorer locates every occurrence on its folio. The vector search explains each similarity through glyph order, neighboring words and manuscript layout. A held-out word-order prediction succeeded on a small subset of repeated pairs; the Latin and planetary-name tests document where proposed meanings failed. [Download the offline explorer](https://github.com/karimifarzam/Voynich-Manuscript/raw/refs/heads/main/lexicon/explorer/word-explorer.zip) · [Full frequency table by panel](lexicon/index-data/word-pages.csv.gz) · [Experiments and decipherment methods](lexicon/METHODS.md)

**[Scroll the web guide](visual-guide/index.html).** One page takes a reader from the object to the tests and the three leading explanations, with charts drawn from the result tables. It offers one reader's weighting of those explanations, which puts text made by rule narrowly ahead when the writing tests are counted, and the working handbook ahead on the pictures alone. Rebuild it with `python publication/web_guide.py`.

**[Open the visual field guide](visual-guide.pdf).** Fourteen illustrated pages trace a glyph from the original ink to a test, place five types of historical comparisons beside dated works, and show which predictions held up. In the stroke-gap experiment two readers located both stroke endpoints at 12 of 14 disputed divisions. Appearance still gives no dependable word reading. [Accessible guide, results and next experiments](research/VISUAL-GUIDE.md) · [Medieval images and credits](research/visual-sources/README.md)

[![A page from the visual guide comparing two readers’ stroke measurements with agreed and disputed boundaries](research/visual-sources/guide-preview.jpg)](visual-guide.pdf)

The [spacing and word-order study](spacing-study.pdf) matched a human reader survey to the manuscript and tested a modern book with a known message. [Full findings](research/SPACING.md)

In the [preceding study](research/MECHANISMS.md), a modern Voynich-like manuscript yielded its known 608-byte message on read-back. It also produced 0.189 bits of association between adjacent word edges within lines and 0.003 bits across a line break. The historical editions give 0.198/0.176 bits within lines and values near zero across breaks. This particular contrast can coexist with an encoded message. Its presence does not identify the mechanism or a plaintext for Beinecke MS 408. [Public fixture, method and constraints](boundaries/published-generator-notes.md)

The [boundary study](boundary-study.pdf) established where associations are strongest and tested the initial `q` on unseen quires. The follow-up fits a small generator to even quires and lets it produce writing on the supplied layouts of odd quires. It approximates the close-space measurements but misses the extent of variation at wide spaces, line starts and in the inventory of words. [Generated and original examples](boundaries/generator-notes.md)

## Pick up the investigation

| If you want to… | Start here |
|---|---|
| Know what is established, contested and new | [Knowledge base](research/KNOWLEDGE-BASE.md): nearly 600 claims, each with its source and a quotation |
| See what holds up in this project and what was corrected | [Audit](research/AUDIT.md) |
| Run the next experiment | [Research handoff](research/HANDOFF.md) |
| Reproduce a result | [Reproduction guide](research/REPRODUCING.md) |
| Inspect a folio or trace a claim to the image | [Illustrated atlas](folio-atlas.pdf) · [209-scan register](scan-register.csv) · [Original facsimile](facsimile/Voynich_Manuscript.pdf) |
| Read the history, provenance and 2026 literature in brief | [Historical and research survey](voynich-study.pdf) · [Source catalogue](source-guide.csv) |
| See which proposed readings were tested and failed | [Decipherment study](decipherment-study.pdf) · [Paired readings](paired-readings.pdf) |
| Change a figure or rebuild a report | [Publication sources and build](publication/README.md) · [Provenance and attribution](research/SOURCES.md) |

## First run

Use Python 3.12 or later. The facsimile, both transcriptions and the word-position data are in a normal clone. The quick check uses the standard library and runs offline.

```sh
git clone https://github.com/karimifarzam/Voynich-Manuscript.git
cd Voynich-Manuscript
python3 scripts/reproduce.py quick
```

To rerun every numerical analysis, install the two dependencies. The run includes fixed-seed simulations and can take several minutes.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py all
```

## Reading the evidence

- **EVA** is a modern notation for marks on the page. The letters in `oky` assign no sounds.
- **ZL** (Zandbergen–Landini) and **IT** (Takahashi) are two transcriptions of one object. A result shared by both is less sensitive to editorial choices. It is not confirmed twice.
- **A scan, a panel and a leaf are different units.** The facsimile has 209 images. The main transcription has 227 panels. Use the register to move between numbering systems.
- **Word counts depend on a convention.** Counting every doubtful space as a break gives 39,026 words in ZL. Ignoring doubtful spaces gives 36,278.
- **Tested and failed.** One alphabet for the zodiac names fits at most two of ten. Labels do not behave as day numbers. The column on f66r does not copy the ring on f57v. The selected plant labels showed no reliable excess of same-panel text matches, with or without initial `q`. [Checks to run before proposing a reading](research/HANDOFF.md)

The manuscript is held by the Beinecke Rare Book and Manuscript Library, Yale University. [Catalogue and original images](https://collections.library.yale.edu/catalog/2002046)
