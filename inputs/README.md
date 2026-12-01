# Comparison data for the manuscript studies

These four datasets supply measurements or readable texts against which the manuscript analyses are checked. Each row gives the source file, what it records, and where to see the experiment that uses it.

| Dataset | Contents and use |
|---|---|
| [Word positions](geometry/word-boxes.csv) | Page coordinates for 37,464 transcribed words, created by the Voynichese project. These rectangles allow estimates of the distance between adjacent forms. [Origin, coordinate units and licence](geometry/NOTICE.md) · [Boundary study](../boundaries/README.md) |
| [Latin passages](latin/sections.jsonl) | Normalized tokens, section references and original URLs for 63 sections of Alberti’s *De pictura* and 34 of *De balneis Puteolanis*. [Editions and normalization procedure](../patterns/transfer/METHODS.txt) · [Section counts and hashes](../patterns/transfer/latin-sections.csv) |
| [Reader judgments](reader-spaces/items.csv) | Koen Gheuens’s published aggregate table for 63 clips. The photo and judgment crosswalk links survey examples to the project’s spacing measurements. [Original study and licence](reader-spaces/NOTICE.md) · [Comparison](../boundaries/reader-spaces/README.md) |
| [Voynichizer sample](voynichizer/NOTICE.md) | Davide Caniatti’s modern [generated manuscript](voynichizer/manoscritto_di_prova.txt) and its [known message](voynichizer/testo_di_prova.txt). The study compares word-edge statistics with the historical manuscript and checks which layout changes preserve the modern message. [Message controls](../boundaries/message-controls/README.md) |

The [facsimile](../facsimile/README.md) and the two [Voynich transcriptions](../transcriptions/README.md) are the primary inputs. [Input checksums](../research/input-sha256.txt) · [Reproduction guide](../research/REPRODUCING.md) · [Research overview](../README.md)
