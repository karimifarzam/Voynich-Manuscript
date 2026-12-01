"""Rebuild the concordance, vectors and standalone explorer from the two pinned editions."""

import csv
import gzip
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import tempfile
import zipfile

import numpy as np

from index import DB_NAME, connect

HERE = Path(__file__).resolve().parent


def run(script, *arguments):
    subprocess.run(
        [sys.executable, str(HERE / script), *map(str, arguments)], check=True
    )


def check_database(rebuilt, released):
    # SQLite versions can serialize matching tables differently. Compare rows in
    # a stable order if the bytes differ, including types and raw source lines.
    with gzip.open(rebuilt) as a, gzip.open(released) as b:
        if sha256(a.read()).digest() == sha256(b.read()).digest():
            return
    db_a, db_b = connect(rebuilt), connect(released)
    try:
        objects = "SELECT type,name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%' ORDER BY name"
        schema = list(map(tuple, db_a.execute(objects)))
        if schema != list(map(tuple, db_b.execute(objects))):
            raise ValueError("Concordance schema differs")
        for kind, name, _ in schema:
            if kind != "table":
                continue
            ncol = len(list(db_a.execute(f'PRAGMA table_info("{name}")')))
            order = ",".join(str(i + 1) for i in range(ncol))
            query = f'SELECT * FROM "{name}" ORDER BY {order}'
            if any(
                tuple(a) != tuple(b)
                for a, b in zip(db_a.execute(query), db_b.execute(query), strict=True)
            ):
                raise ValueError(f"Concordance rows differ: {name}")
    finally:
        db_a.close()
        db_b.close()


def verify_artifacts(work):
    data = work / "index"
    run("index.py", "--output", data)
    released = HERE / "index-data"
    released_artifacts = {p.name for p in released.iterdir()} - {"README.md"}
    if released_artifacts != {p.name for p in data.iterdir()}:
        raise ValueError("Unexpected concordance artifact set")
    for p in data.iterdir():
        q = released / p.name
        if p.name == DB_NAME:
            check_database(p, q)
        else:
            opener = gzip.open if p.suffix == ".gz" else open
            with (
                opener(p, "rt", encoding="utf-8", newline="") as a,
                opener(q, "rt", encoding="utf-8", newline="") as b,
            ):
                if any(
                    x != y for x, y in zip(csv.reader(a), csv.reader(b), strict=True)
                ):
                    raise ValueError(f"Rows differ: {p.name}")

    vectors = work / "vectors"
    run("vectors.py", "--database", data / DB_NAME, "--output", vectors)
    for p in vectors.glob("*.npz"):
        with (
            np.load(p, allow_pickle=False) as a,
            np.load(HERE / "vector-data" / p.name, allow_pickle=False) as b,
        ):
            if set(a.files) != set(b.files) or any(
                not np.array_equal(a[k], b[k]) for k in a.files
            ):
                raise ValueError(f"Vector data differs: {p.name}")
    run("vectors.py", "--database", data / DB_NAME, "--output", vectors, "--check")
    explorer = work / "explorer.html"
    run("explorer/build.py", "--database", data / DB_NAME, "--output", explorer)
    if explorer.read_text(encoding="utf-8") != (
        HERE / "explorer/word-explorer.html"
    ).read_text(encoding="utf-8"):
        raise ValueError("Rebuilt explorer differs")
    for archive_path in (
        explorer.with_suffix(".zip"),
        HERE / "explorer/word-explorer.zip",
    ):
        with zipfile.ZipFile(archive_path) as archive:
            if (
                archive.namelist() != ["word-explorer.html"]
                or archive.read("word-explorer.html") != explorer.read_bytes()
            ):
                raise ValueError("Packaged explorer differs")
    print(
        f"Verified {len(list(data.iterdir()))} concordance artifacts, four sparse indexes and the word explorer."
    )


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="voynich-word-atlas-") as tmp:
        verify_artifacts(Path(tmp))
