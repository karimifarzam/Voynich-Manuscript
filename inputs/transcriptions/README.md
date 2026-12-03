# The two transcriptions of the Voynich writing

Both files describe the same manuscript in IVTFF format using EVA, a convention for typing the visible signs. A line begins with the folio or panel and the address of an inscription. For example, `f1r.1` identifies the first transcribed locus on the first folio’s recto. The signs give a way to compare spellings while their sounds and meanings remain open.

| Edition | How to use it |
|---|---|
| [Zandbergen–Landini, version 3b](ZL3b-n.txt) | Look for full stops at clear divisions and commas at uncertain divisions. Joining or splitting at commas changes counts of words and repeated sequences. |
| [Takeshi Takahashi, normalized version 2a](IT2a-n.txt) | Look up the same locus for another reading of the glyphs and spaces. Compare frequencies within each edition separately. |

For all the transcription symbols, consult the [IVTFF specification](https://www.voynich.nu/software/ivtt/IVTFF_format.pdf) and the [source catalogue](https://www.voynich.nu/transcr.html). The project stores the original edition files byte for byte. The [token reader](../../text-analysis/boundaries/ivtff.py) carries forward the editors’ uncertainty marks, and the [word atlas](../../text-analysis/lexicon/README.md) documents its inclusion criteria. [Input checksums](../../scripts/input-sha256.txt) · [Facsimile and folio crosswalk](../facsimile/README.md) · [Research overview](../../README.md)
