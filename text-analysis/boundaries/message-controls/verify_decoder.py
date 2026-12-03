"""Optional known-key read-back using the local source of the pinned public decoder."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

sys.dont_write_bytecode = True
from message_controls import COMMIT, ORIGINAL, PLAINTEXT_SHA, Fixture, digest, write_csv


KEY = "read-back test on another computer"
HERE = Path(__file__).resolve().parent
REJECTIONS = {"nothing to read: wrong key, or manuscript without a message",
              "nothing to read: wrong key, or altered manuscript"}


def stage_verified(upstream, dest):
    dest.mkdir()
    for row in (HERE/"upstream-blob-ids.txt").read_text().splitlines():
        expected, name = row.split()
        raw = (upstream/name).read_bytes()
        identity = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        if identity != expected:
            raise ValueError(f"{name} differs from {COMMIT}")
        (dest/name).write_bytes(raw)


def verify(item, book, staged, root, published_bytes):
    index, (method, seed, words) = item
    work = root / f"case-{index:02}"
    work.mkdir()
    input_bytes = book.serialize(words)
    manuscript, output = work/"input.txt", work/"readback.txt"
    manuscript.write_bytes(input_bytes)
    command = [sys.executable, "-I", "-B", str(staged/"voynichizzatore.py"), "decode",
               str(manuscript), "--key", KEY, "--out", str(output)]
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    proc = subprocess.run(command, cwd=work, env=env, capture_output=True, text=True, timeout=240)
    raw = output.read_bytes() if output.exists() else None
    same = raw is not None and raw == published_bytes
    if proc.returncode == 0 and same:
        status = "exact published plaintext"
    elif proc.returncode == 1 and raw is None and proc.stderr.strip() in REJECTIONS:
        status = "decoder rejected input"
    elif proc.returncode == 0 and raw is not None:
        status = "different output bytes"
    else:
        raise RuntimeError(f"Decoder execution failed for {method}/{seed}: {proc.stderr[:700]}")
    return dict(intervention=method, seed=seed, input_sha256=digest(input_bytes),
                upstream_commit=COMMIT, decoder_exit=proc.returncode,
                readback=status, output_bytes=len(raw) if raw is not None else "",
                output_sha256=digest(raw) if raw is not None else "",
                decoder_message=proc.stderr.strip() if proc.returncode else "")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--upstream", type=Path, required=True, help="local checkout of pinned Voynichizer v21")
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--jobs", type=int, default=1)
    args = p.parse_args()
    if not 1 <= args.jobs <= 3:
        p.error("--jobs must be 1, 2 or 3")
    published = HERE.parents[2]/"inputs"/"voynichizer"/"testo_di_prova.txt"
    raw = published.read_bytes()
    if digest(raw) != PLAINTEXT_SHA:
        raise ValueError("Unexpected published plaintext")
    book = Fixture()
    with TemporaryDirectory(prefix="voynichizer-message-controls-") as temp:
        root = Path(temp)
        # The historical sources add sibling directories to sys.path. Place them
        # under a private, initially empty parent as well as using Python -I.
        parent = root/"pinned"
        parent.mkdir()
        staged = parent/"src"
        stage_verified(args.upstream, staged)
        items = list(enumerate(book.interventions()))
        first = verify(items[0], book, staged, root, raw)
        if first["intervention"] != ORIGINAL or first["readback"] != "exact published plaintext":
            raise RuntimeError("Original positive control failed")
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            results = [first, *pool.map(lambda item: verify(item, book, staged, root, raw), items[1:])]
    args.output.mkdir(exist_ok=True, parents=True)
    write_csv(args.output/"message-readback.csv", results)


if __name__ == "__main__":
    main()
