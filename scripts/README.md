# Reproduce and verify the research

Run these commands from the repository root with Python 3.

| Command | What it checks |
| --- | --- |
| `python scripts/reproduce.py quick` | Recreates the gallows counts, the 17-place ring test and the zodiac-name search, then compares them with the published outputs. |
| `python scripts/reproduce.py label-census` | Checks the label and word-frequency counts in the six-claim overview against the released table. |
| `python scripts/reproduce.py --help` | Lists the individual analyses and replay options. |
| `python interpretation/verify.py --docs-only` | Checks local links and image paths in Markdown across the repository, including links to Markdown headings. Runs offline from a checkout or extracted source ZIP. |

For dependencies, the full replay and the manuscript reader audit, see the [reproduction guide](../research/REPRODUCING.md).
