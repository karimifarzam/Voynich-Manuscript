"""Generate the standalone offline HTML occurrence explorer from the concordance."""

import argparse
import json
import zipfile
from itertools import groupby
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

SEPARATORS = "^.,-"


def dataset(conn):
    words = [
        r[0]
        for r in conn.execute("SELECT DISTINCT word FROM occurrences ORDER BY word")
    ]
    word_id = {word: i for i, word in enumerate(words)}
    pages = [
        r[0] for r in conn.execute("SELECT DISTINCT folio FROM folios ORDER BY folio")
    ]
    page_id = {page: i for i, page in enumerate(pages)}
    scans = {p: [] for p in pages}
    for r in conn.execute(
        "SELECT folio,pdf_page,yale_url FROM folio_scans ORDER BY pdf_page"
    ):
        if r["folio"] in scans:
            scans[r["folio"]].append([r["pdf_page"], r["yale_url"]])
    editions = {}
    for edition in ("ZL", "IT"):
        stream = conn.execute(
            """
            SELECT o.folio, o.locus, o.locus_no, o.word, o.raw_token, o.clean, o.slot, o.sep,
                   o.edition_position, o.kind, l.source_line
            FROM occurrences o JOIN lines l USING(edition,locus)
            WHERE o.edition=? ORDER BY o.edition_position""",
            (edition,),
        )
        lines, other = [], {}
        for _, group in groupby(stream, key=lambda r: r["locus"]):
            rows = list(group)
            first = rows[0]
            codes = []
            for row in rows:
                if not row["clean"]:
                    other[row["edition_position"]] = row["raw_token"]
                code = (
                    word_id[row["word"]] * 4 + SEPARATORS.index(row["sep"])
                ) * 2 + row["clean"]
                codes.append(code)
            lines.append(
                [
                    page_id[first["folio"]],
                    first["locus_no"],
                    first["kind"],
                    first["source_line"],
                    first["edition_position"],
                    codes,
                ]
            )
        editions[edition] = {"lines": lines, "flagged": other}
    return {
        "words": words,
        "pages": [[p, scans[p]] for p in pages],
        "editions": editions,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--output", type=Path, default=HERE / "word-explorer.html")
    args = parser.parse_args()
    from index import connect

    conn = connect(args.database)
    try:
        data = dataset(conn)
    finally:
        conn.close()
    encoded = json.dumps(data, ensure_ascii=True, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    template = (HERE / "template.html").read_text(encoding="utf-8")
    assert template.count("CORPUS_DATA_HERE") == 1
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        template.replace("CORPUS_DATA_HERE", encoded), encoding="utf-8"
    )
    info = zipfile.ZipInfo("word-explorer.html", date_time=(1980, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    with zipfile.ZipFile(args.output.with_suffix(".zip"), "w") as archive:
        archive.writestr(info, args.output.read_bytes())
    print(f"{args.output}: {args.output.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
