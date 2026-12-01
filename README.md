# The Voynich Manuscript research notebook

This project tests what can be learned from the layout, pictures and writing of Yale’s Beinecke MS 408. No word of the manuscript has a demonstrated translation, here or anywhere else. The repository holds the 209-scan facsimile, two transcriptions, a sourced knowledge base current to **1 December 2026**, and the experiments behind four illustrated studies.

**Start with [the four-page boundary study](boundary-study.pdf).** The last sign of a word helps predict the first sign of the next: after a word ending in `y` the next word begins with `q` 29.6% of the time, against 8.2% after any other word. That link holds only between words written close together. It fades as the measured gap widens and is gone at two character widths. It is absent across a drawing, a line break or a paragraph break. The word forms were therefore chosen with the page layout in view, which rules out a finished text copied out with arbitrary line breaks. Whether the text carries a message remains open. [Methods and tables](boundaries/README.md)

The link itself has been known since the 1970s, and three 2026 preprints reported that it stops at line breaks and drawings. This repository replicates them in public, adds distances measured on the page images, and predicts the initial `q` on quires held out of fitting. [Prior work](research/knowledge-base/05-word-boundaries-and-models.md)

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

To rerun every numerical analysis, install the two dependencies. The full run takes about two minutes.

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
- **Tested and failed.** One alphabet for the zodiac names fits at most two of ten. Labels do not behave as day numbers. The column on f66r does not copy the ring on f57v. Plant labels do not recur in the text beside the matching plant, with or without the initial `q`. [Checks to run before proposing a reading](research/HANDOFF.md)

The manuscript is held by the Beinecke Rare Book and Manuscript Library, Yale University. [Catalogue and original images](https://collections.library.yale.edu/catalog/2002046)
