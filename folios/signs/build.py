"""Inventory primary, alternative, composite and annotation-only signs from both IVTFF files."""

import argparse
import csv
import gzip
import io
import itertools
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "text-analysis"))
from lexicon import index

SIGN = re.compile(r"@\d+;|c[tkpf]h|ch|sh|[a-z]|['I?]")
BRACES = re.compile(r"\{[^{}]+\}")
ALT = re.compile(r"\[([^\]]+)\]")
NUM = re.compile(r"@\d+;")
MARKS = {
    "^": "Locus starts here; normalized separator supplied by the parser.",
    ".": "A clear editorial division between tokens.",
    ",": "A doubtful editorial division between tokens.",
    "-": "A drawing or other interruption in the line. The raw source distinguishes <-> and <~>.",
    "?": "Unreadable material; one placeholder need not denote one historical sign.",
    "<%>": "The editor marks the beginning of a paragraph.",
    "<$>": "The editor marks its end.",
    "[] and :": "Brackets enclose alternatives; a colon separates the possible readings.",
    "{}": "Braces bind strokes into an explicit ligature.",
    "<!...>": "An inline editorial note, including clock positions or suggested Latin-script readings.",
    "<@...>": "An editorial assignment such as the hand identified for the following text.",
    "@digits;": "An extended EVA code; its digits and semicolon form an identifier.",
    "<locus,...>": "The editor supplies the locus, locator and register code.",
    "#": "A source-file comment line outside the transcription.",
}

NOTES = {
    "o": "A common opening or internal unit. It often leads into k or l and also follows q.",
    "e": "An internal unit that permits repetition. A following e or d is particularly frequent.",
    "y": "A marked word-edge unit, especially at the end. Word-final y also participates in a measurable across-space preference.",
    "a": "An internal unit that often opens the sequences ai or ar. The recurring aiin family makes its ordering conspicuous.",
    "d": "An initial or internal sign, often followed by y or a. The double-loop comparison has incompatible known readings across historical sources.",
    "i": "A nearly exclusively internal short-stroke unit. It recurs in runs and often precedes n; whether the entire run is a writing unit remains open.",
    "ch": "A bench-shaped group used mostly initially or internally, often before e or o.",
    "l": "An internal or terminal sign with many word-final occurrences. It can also stand alone.",
    "k": "A tall gallows group used mainly inside words; e and a are frequent followers.",
    "r": "A predominantly terminal sign. The independently measured r–a boundary varies continuously in width and reader judgement.",
    "n": "A strongly terminal sign, often the last member of an i(n) sequence.",
    "t": "A tall gallows group used mainly inside words. Its substitution relationship with k is a distributional question.",
    "q": "A near-initial sign with a pronounced preference for o as the following unit. Its distribution changes with locus type.",
    "sh": "A bench group with an added upper stroke. It is frequently initial and often followed by e or o.",
    "s": "An edge-favouring sign found at both ends of words and alone. One isolated row on f66r is read s by ZL and r by IT.",
    "p": "A tall gallows group, often followed by ch, also especially prominent among paragraph openers.",
    "m": "A strongly terminal sign with a known preference for line-final positions. A grammatical ending is one possible explanation.",
    "cth": "A bench-and-gallows group with t in the chosen segmentation, commonly followed by y or o.",
    "ckh": "A bench-and-gallows group with k, commonly followed by y or e and seldom final.",
    "f": "A tall gallows group that often precedes ch. Several isolated examples can be compared on f66r.",
    "cph": "A bench-and-gallows group with p. Its position is earlier than the right edge in every clean ZL example.",
    "g": "An infrequent, largely terminal sign in ZL. Its ending preference is visible despite its small inventory.",
    "cfh": "The least frequent of the four grouped bench–gallows families in ZL. Its clean ZL examples are initial or internal.",
    "x": "An uncommon form occurring in isolation as well as in strings. Its f66r examples securely locate the shape.",
    "b": "A rare basic EVA form, terminal in every clean ZL occurrence. Word-final distribution is the available constraint.",
    "c": "A scarce standalone c component under this tokenization. Most comparable strokes are grouped into benches; f66r supplies an isolated example.",
    "j": "A rare, positionally mixed sign in ZL. Only a small number of contexts constrain it.",
    "v": "A scarce sign largely represented by single-sign tokens in ZL, with a few longer strings beginning with it.",
    "u": "A rare basic EVA form. Every clean ZL instance is final, including an isolated token.",
    "z": "A rare basic EVA form, chiefly internal in ZL and several times before a.",
    "h": "An uncommon independent h under this convention. All four clean ZL instances are internal; sequences such as ch have already been grouped.",
    "'": "A prime-like mark carried literally in the extended representation. It can occur within a ligature or a token; its particular shape must be checked in the scan.",
    "I": "An exceptional literal uppercase transcription at one source location. The uppercase form is retained and excluded from ordinary lowercase-glyph counts.",
    "?": "The transcriber marks unreadable material. It cannot furnish an alphabetical identity or a reliable number of underlying strokes.",
}


def source_versions(raw):
    parts = []
    previous = 0
    for m in ALT.finditer(raw):
        parts.extend([[raw[previous : m.start()]], m[1].split(":")])
        previous = m.end()
    parts.append([raw[previous:]])
    return list(dict.fromkeys("".join(p) for p in itertools.product(*parts)))


def components(text):
    plain = text.replace("{", "").replace("}", "")
    units = SIGN.findall(plain)
    if "".join(units) != plain:
        raise ValueError("Unaccounted sign: " + text)
    return units


def write(path, rows, compressed=False):
    def out(s):
        w = csv.DictWriter(s, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    if compressed:
        with path.open("wb") as b, gzip.GzipFile(
            filename="", mode="wb", fileobj=b, mtime=0
        ) as g, io.TextIOWrapper(g, encoding="utf8", newline="") as s:
            out(s)
    else:
        with path.open("w", encoding="utf8", newline="") as s:
            out(s)


def write_catalog(path, rows):
    parts = [
        "# A field entry for every encoded form",
        "",
        "Entries refer to the original transcription slot. The counts in this guide use first readings, including partly legible words. The CSV also gives strict-clean start, interior and end counts. Each scan link opens the full Yale image. The form printed in monospace identifies the modern transcription.",
        "",
    ]
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["layer"]].append(row)
    for kind, items in grouped.items():
        parts.extend(["## " + kind.capitalize(), ""])
        parts.extend(
            [
                "| Form | First-reading instances, ZL / IT | Example, zero-based slot | Best supported interpretation |",
                "|---|---:|---|---|",
            ]
        )
        for r in items:
            ed = "ZL" if r["ZL_raw_example"] else "IT"
            loc = r[ed + "_example_locus"]
            if not loc:
                loc = "Source-file comment"
            slot = r[ed + "_example_slot"]
            addr = f"{loc}, slot {slot}" if slot != "" else loc
            raw = r[ed + "_raw_example"]
            if raw.startswith("#"):
                raw = "editorial comment"
            link = r[ed + "_yale"]
            ref = f"[{addr}]({link})" if link else addr
            form = "`" + r["sign"] + "`"
            ref += f" · `{raw}`" if raw and len(raw) < 60 else ""
            parts.append(
                f"| {form} | {r['ZL_primary']} / {r['IT_primary']} | {ref} | {r['structural_interpretation']} |"
            )
        parts.append("")
    parts.extend(
        [
            "No row has an established sound, numerical value, plaintext letter or word expansion. When a single line or isolated label supplies the only example, its location is the result. [Primary counts and alternative roles](sign-catalog.csv) · [Photographic examples](f66r-signs.png)",
            "",
        ]
    )
    path.write_text("\n".join(parts), encoding="utf8")


def main(out):
    db = index.connect()
    stats = defaultdict(Counter)
    examples = {}
    contexts = defaultdict(Counter)
    positions = defaultdict(Counter)
    braced_code = Counter()

    def edge(first, last):
        return (
            "alone" if first and last else "opening" if first else "ending" if last else "internal"
        )

    seen = defaultdict(set)
    evidence = []
    marks = defaultdict(Counter)
    keys = [
        "grouped",
        "extended code",
        "explicit ligature",
        "modifier",
        "literal other",
        "unreadable",
    ]

    def layer(g):
        if g.startswith("{"):
            return "explicit ligature"
        if g.startswith("@"):
            return "extended code"
        return {"'": "modifier", "I": "literal other", "?": "unreadable"}.get(g, "grouped")

    scans = {
        r["folio"]: r["yale_url"]
        for r in db.execute("select * from folio_scans order by pdf_page desc")
    }
    clean_rows = {
        (r["edition"], r["glyph"]): r for r in db.execute("select * from glyph_statistics")
    }

    def record(ed, s, mode, at, ctx="", where="", neighbors=""):
        rowkey = layer(s), s
        stats[rowkey][ed, mode] += 1
        if mode == "primary":
            contexts[rowkey, ed][at["register"]] += 1
            seen[rowkey, ed].add(at["folio"])
        if (rowkey, ed, mode) not in examples:
            examples[rowkey, ed, mode] = (at["folio"], at["locus"], at.get("slot", ""), ctx)
        if rowkey[0] != "grouped" or mode != "primary":
            evidence.append(
                dict(
                    edition=ed,
                    layer=rowkey[0],
                    sign=s,
                    mode=mode,
                    folio=at["folio"],
                    locus=at["locus"],
                    slot=at.get("slot", ""),
                    source_line=at.get("source_line", ""),
                    offset=where,
                    raw_token_or_mention=ctx,
                    neighbors=neighbors,
                    yale=scans.get(at["folio"], ""),
                )
            )

    for ed in ("ZL", "IT"):
        for row in db.execute(
            "select o.*,l.source_line from occurrences o join lines l using(edition,locus) where o.edition=? order by edition_position",
            (ed,),
        ):
            at = dict(row)
            raw = at["raw_token"]
            forms = source_versions(raw)
            primary = components(forms[0])
            assert "".join(primary) == at["word"]
            for i, g in enumerate(primary):
                positions[(layer(g), g), ed][edge(i == 0, i == len(primary) - 1)] += 1
                record(ed, g, "primary", at, raw, i, " ".join(primary[max(0, i - 1) : i + 2]))
            primary_ligs = BRACES.findall(forms[0])
            for match in BRACES.finditer(forms[0]):
                lig = match[0]
                positions[(layer(lig), lig), ed][
                    edge(match.start() == 0, match.end() == len(forms[0]))
                ] += 1
                for code in NUM.findall(lig):
                    braced_code[ed, code] += 1
                record(ed, lig, "primary", at, raw)
            other = set()
            for v in forms[1:]:
                alt = Counter(components(v) + BRACES.findall(v))
                extra = alt - Counter(primary + primary_ligs)
                other.update(extra)
            for g in sorted(other):
                record(ed, g, "alternative_extra_slot", at, raw)
            marks[ed][at["sep"]] += 1
            marks[ed]["[] and :"] += int(bool(ALT.search(raw)))
            marks[ed]["{}"] += len(BRACES.findall(raw))
            marks[ed]["@digits;"] += len(NUM.findall(raw))
            marks[ed]["?"] += raw.count("?")
        src = index.ivtff.read_bytes(index.ivtff.EDITIONS[ed])
        page = ""
        last = ""
        for num, line in enumerate(src.splitlines(), 1):
            h = index.ivtff.PAGE.match(line)
            if h:
                page = h[1]
                last = ""
            loc = index.ivtff.LOCUS.match(line)
            if loc:
                marks[ed]["<locus,...>"] += 1
                last = page + "." + loc[2]
                matches = re.findall(r"<[^>]*>", loc[5])
                comment = " ".join(x for x in matches if x.startswith("<!"))
                for tag in matches:
                    if tag in ("<%>", "<$>"):
                        marks[ed][tag] += 1
                    elif tag.startswith("<!"):
                        marks[ed]["<!...>"] += 1
                    elif tag.startswith("<@"):
                        marks[ed]["<@...>"] += 1
                for code in NUM.findall(comment):
                    record(
                        ed,
                        code,
                        "inline_comment_mention",
                        dict(folio=page, locus=last, source_line=num),
                        comment,
                    )
            elif line.startswith("#"):
                marks[ed]["#"] += 1
                for code in NUM.findall(line):
                    record(
                        ed,
                        code,
                        "file_comment_mention",
                        dict(folio=page, locus="", source_line=num),
                        line,
                    )
    rows = []
    for (kind, sign), cnt in sorted(
        stats.items(),
        key=lambda kv: (
            keys.index(kv[0][0]),
            -sum(kv[1][ed, "primary"] for ed in ("IT", "ZL")),
            kv[0][1],
        ),
    ):
        key = kind, sign
        r = dict(layer=kind, sign=sign)
        for ed in ("ZL", "IT"):
            cc = clean_rows.get((ed, sign))
            for k in (
                "primary",
                "alternative_extra_slot",
                "inline_comment_mention",
                "file_comment_mention",
            ):
                r[ed + "_" + k] = cnt[ed, k]
            for role in ("alone", "opening", "internal", "ending"):
                r[ed + "_primary_" + role] = positions[key, ed][role]
            assert sum(positions[key, ed].values()) == cnt[ed, "primary"]
            r[ed + "_primary_in_explicit_ligature"] = (
                braced_code[ed, sign] if kind == "extended code" else ""
            )
            r[ed + "_primary_panels"] = len(seen[key, ed])
            for k in (
                "occurrences",
                "initial_occurrences",
                "internal_occurrences",
                "final_occurrences",
            ):
                r[ed + "_strict_" + k] = cc[k] if cc else 0
            priorities = [
                "primary",
                "alternative_extra_slot",
                "inline_comment_mention",
                "file_comment_mention",
            ]
            ex = next(
                (examples[key, ed, k] for k in priorities if (key, ed, k) in examples),
                ("", "", "", ""),
            )
            r[ed + "_example_locus"] = ex[1]
            r[ed + "_example_slot"] = ex[2]
            r[ed + "_raw_example"] = ex[3]
            r[ed + "_yale"] = scans.get(ex[0], "")
        preferred = "ZL" if cnt["ZL", "primary"] else "IT"
        n = cnt[preferred, "primary"]
        dominant = contexts[key, preferred].most_common(1)
        if sign in NOTES:
            statement = NOTES[sign]
        elif n:
            where, k = dominant[0]
            statement = (
                f"The transcriber groups these components in braces."
                if kind == "explicit ligature"
                else "The extended EVA identifier records a distinctive shape or a component of a larger form."
            )
            place, amount = positions[key, preferred].most_common(1)[0]
            phrase = {
                "alone": "stand alone",
                "opening": "open a longer spelling",
                "internal": "lie inside a longer spelling",
                "ending": "close a longer spelling",
            }[place]
            statement += f" {amount}/{n} {phrase} and {k}/{n} occur in the {where} register."
            if kind == "extended code" and braced_code[preferred, sign]:
                statement += f" {braced_code[preferred,sign]}/{n} occur inside explicit ligatures."
        elif cnt["ZL", "alternative_extra_slot"] + cnt["IT", "alternative_extra_slot"]:
            statement = "A possible shape recorded in an alternative reading. Neither edition requires it in its primary text."
        else:
            statement = "A numbered mark mentioned in editorial commentary. It has no token slot with this code in either edition."
        r["structural_interpretation"] = statement
        r["value_status"] = (
            "Editorial placeholder, no sign value."
            if sign == "?"
            else "A numerical value, pronunciation, Latin expansion or lexical meaning is unestablished."
        )
        rows.append(r)
    write(out / "sign-catalog.csv", rows)
    write_catalog(out / "CATALOG.md", rows)
    write(out / "marked-sites.csv.gz", evidence, True)
    write(
        out / "editorial-notation.csv",
        [
            dict(notation=k, meaning=v, ZL=marks["ZL"][k], IT=marks["IT"][k])
            for k, v in MARKS.items()
        ],
    )
    print("Per-layer distinct entries:", dict(Counter(r["layer"] for r in rows)))
    print(
        "Non-default possibilities / comment-only:",
        [
            r["sign"]
            for r in rows
            if not r["ZL_primary"]
            and not r["IT_primary"]
            and (r["ZL_inline_comment_mention"] or r["ZL_file_comment_mention"])
        ],
    )
    print("Counts:", len(rows), len(evidence))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    main(args.output)
