# The Voynich Manuscript research notebook

This project investigates what can be read from the layout, pictures and writing of Yale’s Beinecke MS 408. It includes the 209-scan facsimile, a folio-by-folio atlas, a source review through **30 November 2026**, two transcriptions, and the experiments behind three illustrated studies. No word has acquired a securely demonstrated translation.

**Start with [the seven-page decipherment study](decipherment-study.pdf).** Page 4 shows the strongest result. For comparable spellings on the same panel and in the same line position, 354 of 457 prefixed forms such as `qokeedy` follow a word ending in EVA `y`. Only 181 of 432 unprefixed forms such as `okeedy` do. The second transcription gives a similar result. On f108v, however, the exact same preceding word occurs before both alternatives. A model of the writing should account for both observations. [Counts and controls](decipherment/nulls/README.txt) · [Original folio](https://collections.library.yale.edu/catalog/2002046?child_oid=1006265)

## Pick up the investigation

| If you want to… | Start here |
|---|---|
| Run the next experiment | [Research handoff](research/HANDOFF.md) gives three concrete questions, the files to use and the outcomes that would change the interpretation. |
| Reproduce a result | [Reproduction guide](research/REPRODUCING.md) covers the quick check, the full run and commands for individual experiments. |
| Inspect a folio or trace a claim to the image | [Illustrated atlas](folio-atlas.pdf) · [209-scan register](scan-register.csv) · [Original facsimile](facsimile/Voynich_Manuscript.pdf) |
| Understand the date, provenance, proposed decipherments and 2026 literature | [Historical and research survey](voynich-study.pdf) · [Source catalogue](source-guide.csv) |
| Compare glyphs, scribal abbreviations, diplomatic ciphers and drawings | [Paired readings](paired-readings.pdf) · [Historical comparanda](patterns/historical-comparanda.csv) |
| See how decipherers validated other ancient scripts and ciphers | [Linear B and Egyptian hieroglyphs](decipherment/historical/ancient.txt) · [Copiale, Mary Stuart and Fontana](decipherment/historical/ciphers.txt) |
| Change a figure or update a report | [Publication sources and build](publication/README.md) · [Input provenance and attribution](research/SOURCES.md) |

## First run

Use Python 3.12. The facsimile and both transcriptions are included in a normal clone. Git LFS is unnecessary. The quick check uses the Python standard library and runs offline.

```sh
git clone https://github.com/karimifarzam/Voynich-Manuscript.git
cd Voynich-Manuscript
python3 scripts/reproduce.py quick
```

To rerun every numerical analysis, create an environment and install the two analysis dependencies.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/reproduce.py all
```

## Reading the evidence

- **EVA** is a modern notation for marks on the page. The letters in `oky` do not assign sounds to the manuscript.
- **ZL** (Zandbergen–Landini) and **IT** (Takahashi) are alternative transcriptions of one physical object. A result shared by both is less sensitive to editorial choices.
- **A scan, a panel and a leaf are different units.** The archive PDF has 209 images. Foldouts can cover several panels, and some images show bindings or flyleaves. The principal transcription inventory spans 227 panels. Use the register to move between numbering systems.
- **An observation and its proposed meaning have different tests.** The column of 34 entries on f66r and the four runs of 17 on its conjoint leaf f57v are visible. The best direct cyclic alignment matched only four entries. The transferable observation is the recurrence of rare forms. [Annotated comparison](decipherment/ring/rare-signs.png) · [Order test](decipherment/ring/README.txt)

The manuscript is held by the Beinecke Rare Book and Manuscript Library, Yale University. [Catalogue and original images](https://collections.library.yale.edu/catalog/2002046)
