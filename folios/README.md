# The manuscript page by page

This folder describes what is on each surviving page: the panels, the writing, the drawings and the leaves that are missing. It records what can be seen and where. Tests of what the pages mean are kept in [interpretation](../interpretation/README.md).

| Looking for | Open |
|---|---|
| **One page or panel** | [227-panel reader](reader/README.md), with [eight section guides](reader/sections/) and the transcribed passages. The [259-page illustrated atlas](reader-atlas.pdf) sets a proposed reading and an alternative beside each panel. |
| **A written sign or a recurring picture** | [Written signs](signs/README.md) and the [sign catalogue](signs/CATALOG.md) · [45 pictorial motifs](motifs/README.md) |
| **A plant** | [129 herbal plates and 16 pharmaceutical panels](botany/README.md) · [Full specimen portraits](botany/herbal.md) · [Pharmaceutical arrays](botany/pharmaceutical.md) |
| **A wheel, a star diagram or a zodiac sign** | [Diagram register](wheels/README.md) · [Sequence of zodiac signs](zodiac-sequence/README.md) |
| **A pool, a figure or a label beside one** | [Bathing-page inventory](baths-text/README.md) · [D’Imperio’s published figure inventory](baths-text/dimperio/) |
| **A dated manuscript to compare a drawing with** | [Historical pictures with identified subjects](comparisons/README.md) |
| **A missing leaf** | [Physical evidence for the gaps](losses/README.md) · [Conjectural replacements for the 28 missing sides](reconstructions/README.md) · [How well predictions did when surviving leaves were hidden](calibration/README.md) |

## Check the reference

Run these from the repository root.

```sh
python folios/verify.py
python folios/verify.py --pdf --rebuild
python folios/verify.py --docs-only
```

The first command audits the panel reader, the sign and motif tables and the reconstructions against the two transcriptions and the scan register. Adding `--pdf` reads both navigable PDFs with PyMuPDF, and `--rebuild` regenerates the machine-derived tables in a temporary folder and compares them. The last command checks every local Markdown link in the repository. [Audit script](verify.py) · [Reproduction guide](../research/REPRODUCING.md) · [Whole-repository directory](../DIRECTORY.md)
