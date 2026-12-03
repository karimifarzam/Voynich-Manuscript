# What the studies read

Everything the analyses take as given is here. The first table lists the manuscript itself. The second lists four datasets that supply measurements or readable texts against which the manuscript analyses are checked. Each row gives the source file, what it records, and where to see the experiment that uses it.

| Primary input | Contents and use |
|---|---|
| [Facsimile](facsimile/README.md) | The [209-image PDF](facsimile/Voynich_Manuscript.pdf) of Beinecke MS 408. The [scan register](facsimile/scan-register.csv) names the folios on each scan. [Panel reader](../folios/reader/README.md) |
| [Transcriptions](transcriptions/README.md) | The Takahashi ([IT](transcriptions/IT2a-n.txt)) and Zandbergen–Landini ([ZL](transcriptions/ZL3b-n.txt)) readings used throughout. The [shared reader](../text-analysis/boundaries/ivtff.py) checks both files against pinned SHA-256 values. |

## Comparison data

| Dataset | Contents and use |
|---|---|
| [Word positions](geometry/word-boxes.csv) | Page coordinates for 37,464 transcribed words, created by the Voynichese project. These rectangles allow estimates of the distance between adjacent forms. [Origin, coordinate units and licence](geometry/NOTICE.md) · [Boundary study](../text-analysis/boundaries/README.md) |
| [Latin passages](latin/sections.jsonl) | Normalized tokens, section references and original URLs for 63 sections of Alberti’s *De pictura* and 34 of *De balneis Puteolanis*. [Editions and normalization procedure](../text-analysis/patterns/transfer/METHODS.txt) · [Section counts and hashes](../text-analysis/patterns/transfer/latin-sections.csv) |
| [Reader judgments](reader-spaces/items.csv) | Koen Gheuens’s published aggregate table for 63 clips. The photo and judgment crosswalk links survey examples to the project’s spacing measurements. [Original study and licence](reader-spaces/NOTICE.md) · [Comparison](../text-analysis/boundaries/reader-spaces/README.md) |
| [Voynichizer sample](voynichizer/NOTICE.md) | Davide Caniatti’s modern [generated manuscript](voynichizer/manoscritto_di_prova.txt) and its [known message](voynichizer/testo_di_prova.txt). The study compares word-edge statistics with the historical manuscript and checks which layout changes preserve the modern message. [Message controls](../text-analysis/boundaries/message-controls/README.md) |

[Input checksums](../scripts/input-sha256.txt) · [Reproduction guide](../research/REPRODUCING.md) · [Research overview](../README.md)
