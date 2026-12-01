# The Voynich Manuscript research notebook

This project tests what can be learned from the layout, pictures and writing of Yale’s Beinecke MS 408. No word of the manuscript has a demonstrated translation, here or anywhere else. The repository holds the 209-scan facsimile, two transcriptions, a sourced knowledge base current to **1 December 2026**, and the evidence and code behind seven illustrated reports.

**Start with [the new illustrated study](spacing-study.pdf) or [the results and images](research/SPACING.md).** We matched 47 hand-measured spaces to the manuscript and both transcriptions. At two sites with identically overlapping word boxes, the original survey’s readers chose “two words” 32% and 95% of the time. On the same writing line, frequently associated sign pairs learned from other quires tend to occupy the tighter position. We also shuffled a modern book with a known message: rearranging words within pages erased the measured edge pattern while preserving all 608 plaintext bytes.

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
