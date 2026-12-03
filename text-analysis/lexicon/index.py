"""Build a two-edition concordance with auditable IVTFF positions and glyph sequences.

Run from the repository root: python text-analysis/lexicon/index.py --output text-analysis/lexicon/index-data
Read the bundled SQLite database: from lexicon.index import connect
"""

import argparse
import csv
import gzip
import io
import itertools
import json
import os
import re
import shutil
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from contextlib import contextmanager
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "text-analysis/boundaries"))
import ivtff

OUTPUT = HERE / "index-data"
DB_NAME = "concordance.sqlite3.gz"
SCHEMA_VERSION = 1
ATOMS = re.compile(r"<[^>]*>|\[[^\]]*\]|\{[^}]*\}|@[0-9]+;|[^\s]")

SCHEMA = """
CREATE TABLE metadata (key TEXT PRIMARY KEY,value TEXT NOT NULL) WITHOUT ROWID;
CREATE TABLE folios (edition TEXT,folio TEXT,panel_order INTEGER,quire INTEGER,section TEXT,
 language TEXT,hand TEXT,quire_code TEXT,leaf TEXT,variables TEXT,
 PRIMARY KEY (edition,folio)) WITHOUT ROWID;
CREATE TABLE folio_scans (folio TEXT,pdf_page INTEGER,yale_url TEXT,pdf_url TEXT,
 PRIMARY KEY(folio,pdf_page)) WITHOUT ROWID;
CREATE TABLE lines (edition TEXT,folio TEXT,locus TEXT,locus_no INTEGER,line_order INTEGER,
 folio_line INTEGER,locator TEXT,kind TEXT,register TEXT,hand TEXT,source_line INTEGER,
 raw TEXT,slots INTEGER,clean_slots INTEGER,PRIMARY KEY(edition,locus)) WITHOUT ROWID;
CREATE TABLE occurrences (edition TEXT,folio TEXT,locus TEXT,locus_no INTEGER,slot INTEGER,
 edition_position INTEGER,folio_position INTEGER,word TEXT,sep TEXT,flags TEXT,clean INTEGER,
 para_start INTEGER,para_end INTEGER,kind TEXT,register TEXT,raw_token TEXT,
 occurrence_number INTEGER,previous_position INTEGER,gap_since_previous INTEGER,
 PRIMARY KEY(edition,locus,slot)) WITHOUT ROWID;
CREATE TABLE alternatives (edition TEXT,locus TEXT,slot INTEGER,variant_number INTEGER,
 word TEXT,PRIMARY KEY(edition,locus,slot,variant_number)) WITHOUT ROWID;
CREATE TABLE comma_joined (edition TEXT,folio TEXT,locus TEXT,first_slot INTEGER,last_slot INTEGER,
 word TEXT,clean INTEGER,sep TEXT,register TEXT,
 PRIMARY KEY(edition,locus,first_slot)) WITHOUT ROWID;
CREATE TABLE source_exclusions (edition TEXT,folio TEXT,locus TEXT,kind TEXT,
 source_line INTEGER,reason TEXT,raw TEXT);
CREATE TABLE words (edition TEXT,word TEXT,occurrences INTEGER,panels INTEGER,loci INTEGER,
 glyphs TEXT,glyph_count INTEGER,first_position INTEGER,last_position INTEGER,
 first_locus TEXT,last_locus TEXT,PRIMARY KEY(edition,word)) WITHOUT ROWID;
CREATE TABLE word_pages (edition TEXT,word TEXT,folio TEXT,occurrences INTEGER,
 loci INTEGER,first_position INTEGER,last_position INTEGER,PRIMARY KEY(edition,word,folio)) WITHOUT ROWID;
CREATE TABLE word_glyphs (edition TEXT,word TEXT,glyph_index INTEGER,glyph TEXT,
 PRIMARY KEY(edition,word,glyph_index)) WITHOUT ROWID;
CREATE VIEW glyph_occurrences AS SELECT o.edition,o.word,o.folio,o.locus,o.slot,o.edition_position,
 g.glyph_index,g.glyph FROM occurrences o JOIN word_glyphs g ON g.edition=o.edition AND g.word=o.word WHERE o.clean=1;
CREATE VIEW glyph_pages AS SELECT p.edition,p.folio,g.glyph,SUM(p.occurrences) AS occurrences,
 COUNT(DISTINCT p.word) AS word_types,
 SUM(CASE WHEN g.glyph_index=0 THEN p.occurrences ELSE 0 END) AS initial_occurrences,
 SUM(CASE WHEN g.glyph_index=w.glyph_count-1 THEN p.occurrences ELSE 0 END) AS final_occurrences
 FROM word_pages p JOIN words w USING(edition,word) JOIN word_glyphs g USING(edition,word)
 GROUP BY p.edition,p.folio,g.glyph;
CREATE TABLE glyph_ngrams (edition TEXT,n INTEGER,sequence TEXT,occurrences INTEGER,word_types INTEGER,
 initial_occurrences INTEGER,final_occurrences INTEGER,internal_occurrences INTEGER,
 PRIMARY KEY(edition,n,sequence)) WITHOUT ROWID;
CREATE VIEW glyph_statistics AS SELECT edition,sequence AS glyph,occurrences,word_types,
 initial_occurrences,final_occurrences,internal_occurrences FROM glyph_ngrams WHERE n=1;
CREATE VIEW reading_counts AS SELECT edition,word,COUNT(*) AS all_occurrences,SUM(clean) AS clean_occurrences,
 COUNT(*)-SUM(clean) AS flagged_or_nonstandard_occurrences FROM occurrences GROUP BY edition,word;
CREATE VIEW comma_joined_words AS SELECT edition,word,COUNT(*) AS occurrences,COUNT(DISTINCT folio) AS panels
 FROM comma_joined WHERE clean=1 GROUP BY edition,word;
CREATE VIEW lexical_frequencies AS
 SELECT edition,CASE WHEN edition='ZL' THEN 'doubtful spaces split' ELSE 'editorial spaces' END AS spacing,
 word,occurrences,panels FROM words UNION ALL
 SELECT edition,'doubtful spaces joined',word,occurrences,panels FROM comma_joined_words;
CREATE VIEW coverage_by_locus_kind AS SELECT l.edition,l.kind,l.register,COUNT(*) AS loci,COUNT(DISTINCT l.folio) AS panels,
 SUM(l.slots) AS all_slots,SUM(l.clean_slots) AS clean_slots,SUM(l.slots)-SUM(l.clean_slots) AS other_slots
 FROM lines l GROUP BY l.edition,l.kind,l.register;
"""

INDEXES = """
CREATE UNIQUE INDEX occurrence_order ON occurrences(edition,edition_position);
CREATE INDEX occurrence_spelling ON occurrences(edition,word,clean,edition_position);
CREATE INDEX occurrence_folio ON occurrences(edition,folio,folio_position);
CREATE INDEX lookup_alternative ON alternatives(edition,word);
CREATE INDEX page_words ON word_pages(edition,folio,word);
CREATE INDEX comma_spelling ON comma_joined(edition,word,clean);
CREATE INDEX lookup_glyph ON word_glyphs(edition,glyph);
"""


def connect(path=None):
    """Open the gzip release in memory or an existing SQLite file read-only."""
    path = Path(path or OUTPUT / DB_NAME)
    if path.suffix == ".gz":
        conn = sqlite3.connect(":memory:")
        with gzip.open(path, "rb") as stream:
            conn.deserialize(stream.read())
        conn.execute("PRAGMA query_only=ON")
    else:
        conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
    if conn.execute("PRAGMA user_version").fetchone()[0] != SCHEMA_VERSION:
        conn.close()
        raise ValueError("Unsupported concordance schema version")
    conn.row_factory = sqlite3.Row
    return conn


def register(kind):
    if kind in ("P0", "P1"):
        return "paragraph"
    return {"P": "other paragraph", "L": "label", "C": "circular", "R": "radial"}.get(
        kind[0], "other"
    )


def raw_tokens(source):
    """Keep literal reading alternatives, ligatures, and special signs in lexical spans."""
    pieces, group = [], []
    for match in ATOMS.finditer(source):
        atom = match[0]
        if atom in (".", ",", "<->", "<~>", "<$>"):
            if group:
                pieces.append("".join(group))
                group = []
        elif not atom.startswith("<"):
            group.append(atom)
    if group:
        pieces.append("".join(group))
    return pieces


def alternatives(raw):
    parts = []
    for match in ATOMS.finditer(raw):
        atom = match[0]
        options = atom[1:-1].split(":") if atom.startswith("[") else [atom]
        parts.append([v.replace("{", "").replace("}", "") for v in options])
    return list(dict.fromkeys("".join(a) for a in itertools.product(*parts)))


def insert(db, table, rows):
    if rows:
        marks = ",".join("?" for _ in rows[0])
        db.executemany(f"INSERT INTO {table} VALUES ({marks})", rows)


def group_joined(tokens):
    groups = []
    for token in tokens:
        if token.sep == "," and groups:
            groups[-1].append(token)
        else:
            groups.append([token])
    return groups


def populate(db, edition, inputs):
    name = ivtff.EDITIONS[edition]
    source = ivtff.read_bytes(name, inputs)
    pages = ivtff.parse(source)
    mapped = {}
    exclusions = []
    for i, rawline in enumerate(source.splitlines(), 1):
        match = ivtff.LOCUS.match(rawline)
        if not match:
            continue
        panel, number, locator, kind, raw = match.groups()
        locus = panel + "." + number
        if locator == "!":
            exclusions.append(
                (edition, panel, locus, kind, i, "IVTFF marks locus as nonexistent", raw)
            )
        else:
            if locus in mapped:
                raise ValueError(f"Duplicate IVTFF identifier {locus}")
            mapped[locus] = (i, raw)
    insert(db, "source_exclusions", exclusions)
    position = line_number = 0
    counter = Counter()
    previous = {}
    for panel_number, pg in enumerate(pages):
        insert(
            db,
            "folios",
            [
                (
                    edition,
                    pg.name,
                    panel_number,
                    ord(pg.quire) - 64 if len(pg.quire) == 1 else None,
                    pg.section,
                    pg.language,
                    pg.variables.get("H", ""),
                    pg.quire,
                    pg.leaf,
                    json.dumps(pg.variables, sort_keys=True, separators=(",", ":")),
                )
            ],
        )
        fp = 0
        for folio_line, line in enumerate(pg.loci):
            locus = line.ident
            source_line, raw = mapped.pop(locus)
            reg = register(line.kind)
            lexical = raw_tokens(raw)
            if len(lexical) != len(line.tokens):
                raise ValueError(
                    f"{edition} {locus}: source tokenization count disagrees with IVTFF reader"
                )
            rows, variants = [], []
            for token, spelling in zip(line.tokens, lexical):
                recon, _, _ = ivtff._tokens(spelling)
                if len(recon) != 1 or (recon[0].flags, recon[0].text) != (token.flags, token.text):
                    raise ValueError(
                        f"{edition} {locus} slot {token.index}: raw first reading differs"
                    )
                word = token.text
                ordinal = prior = gap = None
                if token.clean:
                    counter[word] += 1
                    ordinal = counter[word]
                    prior = previous.get(word)
                    if prior is not None:
                        gap = position - prior
                    previous[word] = position
                if "a" in token.flags:
                    vv = alternatives(spelling)
                    assert vv[0] == word
                    variants.extend((edition, locus, token.index, j, w) for j, w in enumerate(vv))
                rows.append(
                    (
                        edition,
                        pg.name,
                        locus,
                        line.number,
                        token.index,
                        position,
                        fp,
                        word,
                        token.sep,
                        token.flags,
                        int(token.clean),
                        int(token.para_start),
                        int(token.para_end),
                        line.kind,
                        reg,
                        spelling,
                        ordinal,
                        prior,
                        gap,
                    )
                )
                fp += 1
                position += 1
            insert(db, "occurrences", rows)
            insert(db, "alternatives", variants)
            insert(
                db,
                "lines",
                [
                    (
                        edition,
                        pg.name,
                        locus,
                        line.number,
                        line_number,
                        folio_line,
                        line.locator,
                        line.kind,
                        reg,
                        line.hand,
                        source_line,
                        raw,
                        len(rows),
                        sum(t.clean for t in line.tokens),
                    )
                ],
            )
            line_number += 1
            if edition == "ZL":
                insert(
                    db,
                    "comma_joined",
                    [
                        (
                            edition,
                            pg.name,
                            locus,
                            g[0].index,
                            g[-1].index,
                            "".join(t.text for t in g),
                            int(all(t.clean for t in g)),
                            g[0].sep,
                            reg,
                        )
                        for g in group_joined(line.tokens)
                    ],
                )
    if mapped:
        raise ValueError(f"Unindexed source loci: {list(mapped)[:4]}")
    db.execute("INSERT INTO metadata VALUES (?,?)", (edition + "_source", name))
    db.execute("INSERT INTO metadata VALUES (?,?)", (edition + "_sha256", ivtff.SHA256[name]))


def summarize(db):
    db.execute(
        """INSERT INTO word_pages SELECT edition,word,folio,COUNT(*),COUNT(DISTINCT locus),
               MIN(edition_position),MAX(edition_position) FROM occurrences WHERE clean=1 GROUP BY edition,word,folio"""
    )
    for ed in ivtff.EDITIONS:
        by_pos = dict(
            db.execute("SELECT edition_position,locus FROM occurrences WHERE edition=?", (ed,))
        )
        profiles = defaultdict(lambda: [0, 0, 0, 0, 0])
        word_rows, positions = [], []
        groups = db.execute(
            """SELECT word, SUM(occurrences),COUNT(*),SUM(loci),MIN(first_position),MAX(last_position)
                           FROM word_pages WHERE edition=? GROUP BY word ORDER BY word""",
            (ed,),
        )
        for word, count, panels, loci, first, last in groups:
            units = ivtff.UNIT.findall(word)
            assert "".join(units) == word
            word_rows.append(
                (
                    ed,
                    word,
                    count,
                    panels,
                    loci,
                    " ".join(units),
                    len(units),
                    first,
                    last,
                    by_pos[first],
                    by_pos[last],
                )
            )
            positions.extend((ed, word, i, g) for i, g in enumerate(units))
            for n in (1, 2, 3):
                seen = set()
                for i in range(len(units) - n + 1):
                    seq = " ".join(units[i : i + n])
                    freq = profiles[n, seq]
                    freq[0] += count
                    if seq not in seen:
                        freq[1] += 1
                        seen.add(seq)
                    if i == 0:
                        freq[2] += count
                    if i + n == len(units):
                        freq[3] += count
                    if i > 0 and i + n < len(units):
                        freq[4] += count
        insert(db, "words", word_rows)
        insert(db, "word_glyphs", positions)
        insert(db, "glyph_ngrams", [(ed, n, seq, *value) for (n, seq), value in profiles.items()])


def add_scans(db, register_path):
    panels = {p[0] for p in db.execute("SELECT DISTINCT folio FROM folios")}
    linked = set()
    with register_path.open(encoding="utf8", newline="") as stream:
        for row in csv.DictReader(stream):
            for folio in row["folio_or_panels"].split(" / "):
                if folio in panels:
                    linked.add(folio)
                    db.execute(
                        "INSERT INTO folio_scans VALUES (?,?,?,?)",
                        (
                            folio,
                            int(row["pdf_page"]),
                            row["yale_image_record"],
                            row["original_pdf_url"],
                        ),
                    )
    if panels != linked:
        raise ValueError(f"Unlinked scan panels: {panels-linked}")


COVERAGE = """
SELECT f.edition,
 (SELECT COUNT(*) FROM folios WHERE edition=f.edition) AS panels,
 (SELECT COUNT(*) FROM lines WHERE edition=f.edition) AS manuscript_loci,
 (SELECT COUNT(*) FROM source_exclusions WHERE edition=f.edition) AS excluded_nonexistent_loci,
 COUNT(*) AS original_slots, SUM(clean) AS clean_slots, SUM(1-clean) AS flagged_or_nonstandard_slots,
 SUM(flags!='') AS flagged_slots, SUM(flags='' AND clean=0) AS nonstandard_unflagged_slots,
 (SELECT COUNT(*) FROM words WHERE edition=f.edition) AS clean_word_types,
 (SELECT COUNT(*) FROM glyph_statistics WHERE edition=f.edition) AS clean_glyph_types,
 (SELECT SUM(occurrences) FROM glyph_statistics WHERE edition=f.edition) AS clean_glyph_instances,
 SUM(sep='^') AS locus_initial_slots,SUM(sep='.') AS clear_separators,SUM(sep=',') AS doubtful_separators,
 SUM(sep='-') AS drawing_or_intrusion_separators,
 (SELECT COUNT(*) FROM alternatives WHERE edition=f.edition AND variant_number>0) AS additional_alternative_spellings
 FROM occurrences f GROUP BY f.edition ORDER BY f.edition
"""

RECURRENCE = """
SELECT edition,spacing,SUM(occurrences) AS all_clean_occurrences,COUNT(*) AS clean_types,
 SUM(occurrences=1) AS hapax_types_and_occurrences,
 SUM(occurrences>=2) AS recurring_types,SUM(CASE WHEN occurrences>=2 THEN occurrences ELSE 0 END) AS recurring_occurrences,
 SUM(occurrences>=2 AND panels=1) AS recurring_one_panel_types,
 SUM(CASE WHEN occurrences>=2 AND panels=1 THEN occurrences ELSE 0 END) AS recurring_one_panel_occurrences,
 SUM(panels>=2) AS multi_panel_types,SUM(CASE WHEN panels>=2 THEN occurrences ELSE 0 END) AS multi_panel_occurrences,
 MAX(occurrences) AS most_frequent_count
 FROM lexical_frequencies GROUP BY edition,spacing ORDER BY edition,spacing DESC
"""

SPECTRUM = """
WITH counts AS (SELECT edition,spacing,occurrences AS frequency,COUNT(*) AS spellings,
 SUM(occurrences) AS tokens,SUM(panels>=2) AS multi_panel_spellings
 FROM lexical_frequencies GROUP BY edition,spacing,occurrences)
SELECT edition,spacing,frequency,spellings,tokens,multi_panel_spellings,
 SUM(spellings) OVER rank_span-spellings+1 AS first_rank,
 SUM(spellings) OVER rank_span AS last_rank,SUM(tokens) OVER rank_span AS cumulative_tokens
 FROM counts WINDOW rank_span AS (PARTITION BY edition,spacing ORDER BY frequency DESC ROWS UNBOUNDED PRECEDING)
 ORDER BY edition,spacing DESC,frequency DESC
"""

SHARED = """
WITH zl AS MATERIALIZED (SELECT * FROM lexical_frequencies WHERE edition='ZL'),
 it AS MATERIALIZED (SELECT * FROM lexical_frequencies WHERE edition='IT'),
 all_words AS (SELECT spacing,word FROM zl UNION
 SELECT s.spacing,it.word FROM (SELECT DISTINCT spacing FROM zl) s CROSS JOIN it)
SELECT a.spacing AS zl_spacing,COUNT(*) AS union_types,COUNT(it.word) AS it_types,COUNT(zl.word) AS zl_types,
 SUM(it.word IS NOT NULL AND zl.word IS NOT NULL) AS shared_types,
 SUM(it.word IS NOT NULL AND zl.word IS NULL) AS it_only_types,
 SUM(it.word IS NULL AND zl.word IS NOT NULL) AS zl_only_types,
 SUM(COALESCE(it.occurrences,0)) AS it_clean_tokens,SUM(COALESCE(zl.occurrences,0)) AS zl_clean_tokens,
 SUM(CASE WHEN zl.word IS NOT NULL THEN COALESCE(it.occurrences,0) ELSE 0 END) AS it_tokens_of_shared_types,
 SUM(CASE WHEN it.word IS NOT NULL THEN COALESCE(zl.occurrences,0) ELSE 0 END) AS zl_tokens_of_shared_types
 FROM all_words a LEFT JOIN it ON it.word=a.word LEFT JOIN zl ON zl.word=a.word AND zl.spacing=a.spacing
 GROUP BY a.spacing ORDER BY a.spacing DESC
"""


EXPORTS = {
    "recurrence-summary.csv": RECURRENCE,
    "frequency-spectrum.csv": SPECTRUM,
    "shared-vocabulary.csv": SHARED,
    "occurrences.csv.gz": "SELECT * FROM occurrences ORDER BY edition,edition_position",
    "words.csv.gz": "SELECT * FROM words ORDER BY edition,occurrences DESC,word",
    "word-pages.csv.gz": "SELECT w.* FROM word_pages w JOIN folios f USING(edition,folio) ORDER BY w.edition,w.word,f.panel_order",
    "loci.csv.gz": "SELECT * FROM lines ORDER BY edition,line_order",
    "folios.csv": "SELECT * FROM folios ORDER BY edition,panel_order",
    "folio-scans.csv": "SELECT * FROM folio_scans ORDER BY pdf_page,folio",
    "glyph-pages.csv.gz": "SELECT g.* FROM glyph_pages g JOIN folios f USING(edition,folio) ORDER BY g.edition,f.panel_order,g.occurrences DESC,g.glyph",
    "glyph-statistics.csv": "SELECT * FROM glyph_statistics ORDER BY edition,occurrences DESC,glyph",
    "glyph-ngrams.csv.gz": "SELECT * FROM glyph_ngrams ORDER BY edition,n,occurrences DESC,sequence",
    "reading-counts.csv.gz": "SELECT * FROM reading_counts ORDER BY edition,all_occurrences DESC,word",
    "comma-joined.csv.gz": "SELECT c.* FROM comma_joined c JOIN lines l USING(edition,locus) ORDER BY c.edition,l.line_order,c.first_slot",
    "comma-joined-words.csv.gz": "SELECT * FROM comma_joined_words ORDER BY edition,occurrences DESC,word",
    "alternatives.csv.gz": "SELECT a.* FROM alternatives a JOIN lines l USING(edition,locus) ORDER BY a.edition,l.line_order,a.slot,a.variant_number",
    "source-exclusions.csv": "SELECT * FROM source_exclusions ORDER BY edition,source_line",
    "coverage.csv": COVERAGE,
    "coverage-by-kind.csv": "SELECT * FROM coverage_by_locus_kind ORDER BY edition,kind",
    "coverage-by-flags.csv": "SELECT edition,flags,clean,COUNT(*) AS slots FROM occurrences GROUP BY edition,flags,clean ORDER BY edition,flags,clean",
}


@contextmanager
def compressed_output(path):
    with path.open("wb") as dest, gzip.GzipFile(
        filename="", fileobj=dest, mode="wb", mtime=0, compresslevel=6
    ) as stream:
        yield stream


def export(db, path, query):
    cursor = db.execute(query)

    def write(stream):
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow([c[0] for c in cursor.description])
        writer.writerows(cursor)

    if path.suffix == ".gz":
        with compressed_output(path) as binary:
            with io.TextIOWrapper(binary, encoding="utf8", newline="") as stream:
                write(stream)
    else:
        with path.open("w", encoding="utf8", newline="") as stream:
            write(stream)


def audit(db):
    if db.execute("PRAGMA integrity_check").fetchone() != ("ok",):
        raise RuntimeError("SQLite integrity check failed")
    checks = {
        "contiguous source slots": """SELECT 1 FROM occurrences GROUP BY edition,locus
              HAVING MIN(slot)!=0 OR MAX(slot)+1!=COUNT(*) LIMIT 1""",
        "continuous edition order": """SELECT 1 FROM occurrences GROUP BY edition
              HAVING MIN(edition_position)!=0 OR MAX(edition_position)+1!=COUNT(*) LIMIT 1""",
        "source locus slot counts": """SELECT 1 FROM lines l LEFT JOIN occurrences o USING(edition,locus)
              GROUP BY l.edition,l.locus HAVING l.slots!=COUNT(o.slot) OR l.clean_slots!=COALESCE(SUM(o.clean),0) LIMIT 1""",
        "clean-word frequency totals": """SELECT 1 FROM words w GROUP BY w.edition
              HAVING SUM(occurrences)!=(SELECT COUNT(*) FROM occurrences o WHERE o.edition=w.edition AND o.clean=1)""",
        "ordered-glyph totals": """SELECT 1 FROM words w GROUP BY w.edition HAVING
              SUM(glyph_count*occurrences)!=(SELECT SUM(occurrences) FROM glyph_statistics g WHERE g.edition=w.edition)""",
        "first and recurrent positions": """SELECT 1 FROM (
              SELECT edition_position,occurrence_number,previous_position,gap_since_previous,
              ROW_NUMBER() OVER same_word AS ordinal,LAG(edition_position) OVER same_word AS prev
              FROM occurrences WHERE clean=1 WINDOW same_word AS (PARTITION BY edition,word ORDER BY edition_position))
              WHERE occurrence_number!=ordinal OR previous_position IS NOT prev OR
              gap_since_previous IS NOT edition_position-prev LIMIT 1""",
        "joined runs cover each original ZL slot once": """SELECT 1 FROM lines l LEFT JOIN comma_joined c USING(edition,locus)
              WHERE l.edition='ZL' GROUP BY l.locus HAVING l.slots!=COALESCE(SUM(c.last_slot-c.first_slot+1),0) LIMIT 1""",
    }
    for label, query in checks.items():
        if db.execute(query).fetchone() is not None:
            raise ValueError("Concordance audit failed: " + label)


def build(inputs, out, scan_register):
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".index-", dir=out) as tmp:
        tmp = Path(tmp)
        sqlite_path = tmp / "concordance.sqlite3"
        db = sqlite3.connect(sqlite_path)
        try:
            db.execute("PRAGMA page_size=4096")
            db.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
            db.executescript(SCHEMA)
            for ed in ivtff.EDITIONS:
                populate(db, ed, inputs)
            summarize(db)
            db.executescript(INDEXES)
            add_scans(db, scan_register)
            db.commit()
            audit(db)
            for name, query in EXPORTS.items():
                export(db, tmp / name, query)
            db.execute("VACUUM")
        finally:
            db.close()
        with sqlite_path.open("rb") as source, compressed_output(tmp / DB_NAME) as dest:
            shutil.copyfileobj(source, dest)
        # Publish only finished artifacts, with the verified database moved last.
        for name in [*EXPORTS, DB_NAME]:
            os.replace(tmp / name, out / name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--inputs", type=Path, default=ivtff.DEFAULT_INPUTS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--scan-register", type=Path, default=ROOT / "inputs/facsimile/scan-register.csv")
    args = parser.parse_args()
    build(args.inputs, args.output, args.scan_register)
