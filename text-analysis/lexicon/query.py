"""Look up an EVA spelling, every panel and occurrence, and explainable similar forms."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

if __package__:
    from .index import connect
    from .vectors import DATA, FAMILIES, PROFILES, WordVectors, units
else:
    from index import connect
    from vectors import DATA, FAMILIES, PROFILES, WordVectors, units


def natural(text):
    value = int(text)
    if value < 0:
        raise argparse.ArgumentTypeError("Use a nonnegative integer.")
    return value


def family_list(text):
    families = PROFILES.get(text, tuple(text.split(",")))
    if not families or set(families) - set(FAMILIES):
        raise argparse.ArgumentTypeError(
            "Use all, context, shape or a comma-separated list of "
            + ", ".join(FAMILIES)
        )
    return families


def occurrence_limit(text):
    return None if text == "all" else natural(text)


def locations(conn, edition, word, scope):
    return conn.execute(
        """
        SELECT o.folio, o.locus, o.slot, o.edition_position, o.folio_position, o.kind,
               o.register, o.raw_token, o.flags, o.clean, o.sep, l.source_line,
               a.word AS left_word, a.clean AS left_clean,
               b.word AS right_word, b.clean AS right_clean, b.sep AS right_sep
        FROM occurrences o JOIN lines l USING(edition, locus)
        LEFT JOIN occurrences a ON a.edition=o.edition AND a.locus=o.locus AND a.slot=o.slot-1
        LEFT JOIN occurrences b ON b.edition=o.edition AND b.locus=o.locus AND b.slot=o.slot+1
        WHERE o.edition=? AND o.word=? AND (?='all' OR o.clean=1)
        ORDER BY o.edition_position
    """,
        (edition, word, scope),
    )


def word_report(
    conn,
    edition,
    word,
    scope,
    vector_dir,
    families,
    limit,
    explain,
    examples,
    show_vector=0,
):
    rows = list(locations(conn, edition, word, scope))
    raw_count = conn.execute(
        "SELECT count(*) FROM occurrences WHERE edition=? AND word=?", (edition, word)
    ).fetchone()[0]
    report = {
        "edition": edition,
        "scope": scope,
        "word": word,
        "count": len(rows),
        "all_first_reading_count": raw_count,
        "glyphs": units(word),
        "glyph_counts": dict(Counter(units(word))),
    }
    if not rows:
        report["status"] = (
            "Only flagged or non-plain readings. Try --scope all."
            if raw_count
            else "No literal first-reading occurrence in this edition."
        )
        return report
    pages, immediate = Counter(), {"left": Counter(), "right": Counter()}
    for r in rows:
        pages[r["folio"]] += 1
        if r["clean"] and r["left_clean"] and r["sep"] in (".", ","):
            immediate["left"][r["left_word"], r["sep"]] += 1
        if r["clean"] and r["right_clean"] and r["right_sep"] in (".", ","):
            immediate["right"][r["right_word"], r["right_sep"]] += 1
    scans = defaultdict(list)
    for r in conn.execute(
        "SELECT folio,pdf_page,yale_url,pdf_url FROM folio_scans ORDER BY pdf_page"
    ):
        if r["folio"] in pages:
            scans[r["folio"]].append(dict(r))
    report["pages"] = [
        {"folio": p, "count": n, "scans": scans[p]} for p, n in pages.items()
    ]
    selected = rows[:examples]
    report["occurrences"] = [dict(r) for r in selected]
    report["occurrences_omitted"] = len(rows) - len(selected)
    report["neighbor_counts"] = {
        side: [
            {"word": w, "sep": sep, "count": n}
            for (w, sep), n in sorted(counts.items(), key=lambda x: (-x[1], x[0]))[
                :limit
            ]
        ]
        for side, counts in immediate.items()
    }
    report["families"] = list(families)
    if limit or show_vector != 0:
        db = WordVectors(vector_dir / f"{edition}-{scope}.npz")
        source_sha = conn.execute(
            "SELECT value FROM metadata WHERE key=?", (edition + "_sha256",)
        ).fetchone()[0]
        if (db.edition, db.scope, db.source_sha) != (
            edition,
            scope,
            source_sha,
        ) or word not in db.row_id:
            raise ValueError(
                "The vector file and concordance disagree. Rebuild the vector database."
            )
        if show_vector != 0:
            report["vector"] = db.named_vector(word, families, show_vector)
        report["similar"] = db.nearest(word, families, limit, explain) if limit else []
        for match in report["similar"]:
            match["count"] = conn.execute(
                "SELECT count(*) FROM occurrences WHERE edition=? AND word=? AND (?='all' OR clean=1)",
                (edition, match["word"], scope),
            ).fetchone()[0]
    else:
        report["similar"] = []
    return report


def print_report(r):
    print(f"{r['edition']} {r['word']}  |  {r['scope']} scope  |  count {r['count']}")
    if "status" in r:
        print(r["status"])
        return
    print("EVA units in order:", " ".join(r["glyphs"]))
    print("Unit counts:", ", ".join(f"{u}={n}" for u, n in r["glyph_counts"].items()))
    print(
        "Panels in order:",
        ", ".join(f"{p['folio']} ({p['count']})" for p in r["pages"]),
    )
    for row in r["occurrences"]:
        left = row["left_word"] or "[start]"
        right = row["right_word"] or "[end]"
        print(
            f"  {row['locus']} slot {row['slot']} · {row['kind']} · position {row['edition_position']}"
            f" · {left} {row['sep']} [{row['raw_token']}] {row['right_sep'] or '$'} {right}"
            f" · source line {row['source_line']}"
        )
    if r["occurrences_omitted"]:
        print(
            f"  {r['occurrences_omitted']} more. Use --occurrences all for every address."
        )
    for side, counts in r["neighbor_counts"].items():
        print(
            f"Observed {side} neighbors:",
            ", ".join(f"{n['word']} [{n['sep']}] ×{n['count']}" for n in counts)
            or "none",
        )
    if "vector" in r:
        print(
            "Vector weights:",
            ", ".join(f"{x['feature']}={x['weight']:.4f}" for x in r["vector"]),
        )
    print("Similar forms · cosine · occurrence count · leading shared features")
    for m in r["similar"]:
        print(
            f"  {m['word']}  {m['cosine']:.4f}  n={m['count']}  "
            + ", ".join(
                f"{x['feature']} ({x['contribution']:.3f})" for x in m["shared"]
            )
        )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("word", help="case-sensitive literal EVA first-reading form")
    parser.add_argument("--edition", choices=("both", "ZL", "IT"), default="both")
    parser.add_argument("--scope", choices=("clean", "all"), default="clean")
    parser.add_argument(
        "--features",
        type=family_list,
        default=FAMILIES,
        help="all, context, shape or a comma-separated list of feature families",
    )
    parser.add_argument(
        "--neighbors",
        type=natural,
        default=8,
        help="maximum similar types and observed neighbors per side (default 8)",
    )
    parser.add_argument(
        "--shared", type=natural, default=4, help="shared contributions per result"
    )
    parser.add_argument(
        "--vector",
        type=occurrence_limit,
        default=0,
        help="show this many named vector weights, or all (default 0)",
    )
    parser.add_argument(
        "--occurrences",
        type=occurrence_limit,
        default=5,
        help="number of exact occurrence rows to print, or all (default 5)",
    )
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument(
        "--database", type=Path, help="custom concordance SQLite file or SQLite gzip"
    )
    parser.add_argument("--vector-dir", type=Path, default=DATA)
    args = parser.parse_args()
    conn = connect(args.database)
    try:
        editions = ("ZL", "IT") if args.edition == "both" else (args.edition,)
        reports = [
            word_report(
                conn,
                ed,
                args.word,
                args.scope,
                args.vector_dir,
                args.features,
                args.neighbors,
                args.shared,
                args.occurrences,
                args.vector,
            )
            for ed in editions
        ]
    finally:
        conn.close()
    if args.format == "json":
        print(json.dumps(reports, ensure_ascii=False, indent=2))
    else:
        for i, report in enumerate(reports):
            if i:
                print()
            print_report(report)


if __name__ == "__main__":
    main()
