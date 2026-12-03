# Can f57v.3 display 22 distinct signs in one run?

A simple reading of the middle row of a triangular 231-gate table has eleven pairs covering all 22 letters once. A one-sign-per-station alphabet around a wheel also has 22 different entries. **No run of 22 consecutive transcribed entries on Voynich f57v.3 reaches 22 different entries.** After treating every uncertain reading as a different new sign, the highest possible count is 18 in Zandbergen–Landini (ZL) and 19 in Takahashi (IT). A circle of 22 different signs is a requirement of these proposed layouts only. The *Sefer Yeṣirah* has several counting traditions. Its instructions can be written as prose, a table, or sequences of combinations. [Historical comparison](../gates.md) · [Yale facsimile of f57v](https://collections.library.yale.edu/catalog/2002046?child_oid=1006187)

| Reading of f57v.3 | One run of 22 | Eleven from each of two opposite starts, same direction | Eleven from each of two opposite starts, opposed directions |
|---|---:|---:|---:|
| ZL, four runs of 17 | 18 | 13 | 18 |
| IT, four runs of 17 | 19 | 16 | 19 |
| ZL, split all four compound readings `@169;v` into two entries | 17 | 13 | 18 |
| IT, include the trailing 69th entry `n` | 19 | 17 | 19 |

Every cell is the largest attainable **upper bound** over every cyclic start and both directions. With 68 entries, opposite starts are 34 entries apart. With 69 we allow offsets of 34 and 35. These offsets measure positions in the transcription. The marks are not equally spaced on the page. The 11 + 11 alternatives check an alphabet split over opposite parts of a circle. This test requires 22 distinct entries in the aggregate and grants any pairing or order within them. Choosing subsets scattered across unrelated positions would test a different layout.

IVTFF locus f57v.3 is the single circular locus `+Cc`. Dots and IVTFF drawing interruptions delimit the entries. In the primary count each entire diplomatic entry carries its own identity. Individual numerically encoded signs such as `@170;` remain intact. Every `?` can take a different new identity. ZL's `[d:j]` receives this same generous treatment even though its two proposed readings are known. Repeated certain readings must still agree. The two published transcriptions differ in what they recognize as the same sign. The known 17-position pattern is a feature of this locus and explains many duplicates.

For example, at one IT maximum, reading forward from position 10 produces seven unknowns and twelve different certain entries. The certain `r` occurs three times and `t` occurs twice. Even seven entirely new identities cannot yield 22. The line ending in IT has a separate `n` after the four 17-position runs. We report the historical four-run convention and the full transcription. [IVTFF method for the previously studied ring](../../../text-analysis/decipherment/ring/METHODS.txt) · [ZL locus](../../../inputs/transcriptions/ZL3b-n.txt) · [IT locus](../../../inputs/transcriptions/IT2a-n.txt)

Run from the repository root with Python 3.10 or later. The script reads the bundled transcriptions and verifies their hashes. The output directory can be changed using `--output`.

```sh
python interpretation/jewish-mysticism/gates/check.py
```

[Summary by edition and layout](summary.csv) · [Every alignment, positions and exact readings](alignments.csv) · [Code](check.py)
