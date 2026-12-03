# Counts and experiments on the writing

These six studies treat the text as written shapes. None assigns a sound or a meaning to a sign. Tests of particular historical proposals are kept in [interpretation](../interpretation/README.md), and the page-by-page record is in [folios](../folios/README.md).

| Question | Study |
|---|---|
| **Where does a word occur, and what stands beside it?** | [Word index and association database](lexicon/README.md), with the [concordance](lexicon/INDEX.md), an [offline explorer](lexicon/explorer/) and tests of [word order](lexicon/order/), [word roles](lexicon/role/) and [spacing](lexicon/spacing/). |
| **Which parts of the manuscript share vocabulary?** | [Corpus counts](corpus/README.md), including the label census and the [mixed herbal and pharmaceutical gathering](corpus/mixed-quire/). |
| **Does a drawing predict a word?** | [Candidate plant names against paired drawings](cribs/README.md) |
| **Which patterns recur, and how often would they recur by chance?** | [Internal patterns](patterns/README.md): starred entries, labels, phrases, plant captions, joined pools, sign forms and the zodiac. |
| **Does a proposed reading predict anything on another page?** | [Decipherment experiments](decipherment/README.md): names, calendar, objects, paradigms, rings and statistical controls. |
| **What does the space between two words do?** | [Writing and word boundaries](boundaries/README.md), from measured ink gaps to experiments on a modern text with a known message. |

## Code that other folders use

Three modules here are imported throughout the repository. A script that needs one puts this folder, or the module's own folder, on its import path.

| Module | What it provides |
|---|---|
| [boundaries/ivtff.py](boundaries/ivtff.py) | The reader for the two transcriptions. It verifies each file's SHA-256 and keeps separators, line positions, paragraph marks and page variables. |
| [corpus/analyze.py](corpus/analyze.py) | The earlier word-level reader and the panel inventory. |
| [lexicon/index.py](lexicon/index.py) | The concordance builder, and `connect()` for the bundled SQLite database. |

Replay every registered analysis with `python scripts/reproduce.py all` from the repository root. [Reproduction guide](../research/REPRODUCING.md) · [Whole-repository directory](../DIRECTORY.md)
