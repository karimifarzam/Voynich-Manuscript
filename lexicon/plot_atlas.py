"""Build the frequency table and illustration-section heatmap from the concordance."""

import argparse
import csv
from pathlib import Path

from index import connect

HERE = Path(__file__).resolve().parent
SECTIONS = (
    "text",
    "herbal",
    "astronomical",
    "zodiac",
    "biological",
    "cosmological",
    "pharmaceutical",
    "stars",
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    db = connect()
    rows = []
    for ed in ("ZL", "IT"):
        total = db.execute(
            "SELECT SUM(occurrences) FROM words WHERE edition=?", (ed,)
        ).fetchone()[0]
        leaders = db.execute(
            """SELECT * FROM words WHERE edition=?
            ORDER BY occurrences DESC, word LIMIT 40""",
            (ed,),
        ).fetchall()
        for i, word in enumerate(leaders, 1):
            pages = db.execute(
                """SELECT folio,occurrences FROM word_pages WHERE edition=? AND word=?
                ORDER BY first_position""",
                (ed, word["word"]),
            ).fetchall()
            rows.append(
                dict(
                    edition=ed,
                    rank=i,
                    word=word["word"],
                    count=word["occurrences"],
                    percent=round(100 * word["occurrences"] / total, 3),
                    panels=word["panels"],
                    eva_order=word["glyphs"],
                    panels_and_counts=" ".join(f"{p[0]}({p[1]})" for p in pages),
                )
            )
    with (args.output / "frequent-forms.csv").open(
        "w", newline="", encoding="utf8"
    ) as f:
        writer = csv.DictWriter(f, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import colors

    totals = dict(
        db.execute("""SELECT section,SUM(p.occurrences) FROM word_pages p JOIN folios USING(edition,folio)
                                WHERE edition='ZL' GROUP BY section""")
    )
    assert all(totals.get(s, 0) > 0 for s in SECTIONS) and sum(
        totals[s] for s in SECTIONS
    ) == sum(totals.values())
    top = rows[:8]
    rates = []
    section_rows = []
    for row in top:
        counts = dict(
            db.execute(
                """SELECT section,SUM(p.occurrences) FROM word_pages p JOIN folios USING(edition,folio)
                                  WHERE edition='ZL' AND word=? GROUP BY section""",
                (row["word"],),
            )
        )
        rates.append([1000 * counts.get(s, 0) / totals[s] for s in SECTIONS])
        for section, rate in zip(SECTIONS, rates[-1]):
            section_rows.append(
                dict(
                    edition="ZL",
                    word=row["word"],
                    section=section,
                    word_count=counts.get(section, 0),
                    clean_section_tokens=totals[section],
                    per_1000=f"{rate:.4f}",
                )
            )
    with (args.output / "section-frequencies.csv").open(
        "w", newline="", encoding="utf-8"
    ) as stream:
        table = csv.DictWriter(stream, fieldnames=section_rows[0], lineterminator="\n")
        table.writeheader()
        table.writerows(section_rows)
    db.close()

    fig, ax = plt.subplots(figsize=(11, 6.8))
    fig.subplots_adjust(left=0.20, right=0.97, bottom=0.22, top=0.76)
    cmap = colors.LinearSegmentedColormap.from_list(
        "counts", ["#faf8ee", "#d2e7d5", "#71ae9c", "#195950"]
    )
    high = max(max(row) for row in rates)
    ax.imshow(rates, cmap=cmap, vmin=0, vmax=high, aspect="auto")
    ax.set_yticks(
        range(len(top)), [f"{r['word']}   ({r['count']:,})" for r in top], fontsize=11
    )
    ax.set_xticks(
        range(8),
        [
            "Text",
            "Herbal",
            "Astronomy",
            "Zodiac",
            "Bathing",
            "Cosmology",
            "Pharmacy",
            "Starred",
        ],
        fontsize=10,
    )
    ax.tick_params(length=0, pad=8)
    for i, row in enumerate(rates):
        for j, value in enumerate(row):
            ax.text(
                j,
                i,
                f"{value:.1f}",
                ha="center",
                va="center",
                fontsize=10,
                color="white" if value > high * 0.68 else "#172f2d",
            )
    for spine in ax.spines.values():
        spine.set_visible(False)
    fig.text(
        0.07,
        0.92,
        "Where the most frequent spellings occur",
        fontsize=24,
        weight="bold",
        color="#193d36",
    )
    fig.text(
        0.07,
        0.865,
        "Zandbergen–Landini  ·  Eight most frequent clean forms  ·  All transcribed text layouts",
        fontsize=13,
        color="#35564e",
    )
    fig.text(
        0.07,
        0.12,
        "Cells show occurrences per 1,000 clean word tokens in each illustration section. Parentheses give manuscript-wide counts.",
        fontsize=10,
    )
    fig.text(
        0.07,
        0.08,
        "A zero is an observed absence. Foldouts can contain several panels. Section names describe the illustrations.",
        fontsize=10,
    )
    fig.savefig(args.output / "section-frequencies.png", dpi=140, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
