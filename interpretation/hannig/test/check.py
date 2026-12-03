"""Audit the word-initial qo rule in Hannig (2020), with two named Hebrew controls."""

import argparse
import csv
import hashlib
import html
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from itertools import groupby, pairwise
from pathlib import Path
from urllib.request import Request, urlopen
from xml.etree import ElementTree

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "text-analysis"))
from boundaries import ivtff

LEV = "https://raw.githubusercontent.com/openscriptures/morphhb/2408955b1f3a1ea8acfdf5f51155674917e491b0/wlc/Lev.xml"
DEOT = "https://www.sefaria.org/api/texts/Mishneh_Torah%2C_Human_Dispositions.4?context=0&vhe=Torat_Emet_363"
LEV_SHA256 = "e21e70265c9ef500182f8ccb4f4e1186e5a79e1169d24cef23cc479baf07b191"
DEOT_UNITS_SHA256 = "c64ae5504af56d168a6a7edecc35926bb7d6618c5d151509061e7a96611171d8"
CODES_SHA256 = "a104bf18a419f3ea92b88e4e3ac5ccda042328adf7aacecdd2322df4c9be8c2c"
WORKED = {"qotcho": "it will come / it will give", "qoty": "it will come"}
ELIGIBLE_YOD = re.compile("^[ושכלמבה]*י")
PROSE = "P0/P1"


def write(path, rows):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def fetch(url):
    return urlopen(
        Request(url, headers={"User-Agent": "Voynich research, source audit"}),
        timeout=30,
    ).read()


def controls(lev, deot):
    if hashlib.sha256(lev).hexdigest() != LEV_SHA256:
        raise ValueError("Leviticus XML differs from pinned Open Scriptures source")
    rows = []
    for verse in ElementTree.fromstring(lev).findall(".//{*}verse"):
        ref = verse.get("osisID", "")
        if ref.split(".")[1] not in ("13", "14", "15"):
            continue
        codes = []
        for word in verse.findall(
            "{*}w"
        ):  # omit apparatus and its alternative citations
            morph = word.attrib["morph"].removeprefix("H").split("/")
            if any(re.fullmatch("V.i3ms", tag) for tag in morph):
                codes.append("i")
            elif any(re.fullmatch("V.[wj]3ms", tag) for tag in morph):
                codes.append("w")
            else:
                codes.append(".")
        rows.append({"source": "Leviticus", "segment": ref, "codes": "".join(codes)})
    chapter = json.loads(deot)
    assert chapter["heVersionTitle"] == "Torat Emet 363" and len(chapter["he"]) == 23
    if (
        hashlib.sha256("\n".join(chapter["he"]).encode()).hexdigest()
        != DEOT_UNITS_SHA256
    ):
        raise ValueError(
            "The Hebrew chapter differs from the documented Torat Emet edition"
        )
    for unit_number, unit in enumerate(chapter["he"], 1):
        txt = html.unescape(re.sub("<[^>]+>", " ", unit))
        txt = "".join(
            c
            for c in unicodedata.normalize("NFD", txt)
            if not unicodedata.combining(c) and c not in "'’׳״\""
        )
        for sentence_number, sentence in enumerate(txt.split("."), 1):
            words = re.findall("[א-ת]+", sentence)
            if not words:
                continue
            codes = [
                "d" if w.startswith("י") else "p" if ELIGIBLE_YOD.match(w) else "."
                for w in words
            ]
            rows.append(
                {
                    "source": "Maimonides",
                    "segment": f"Deot.4.{unit_number}.{sentence_number}",
                    "codes": "".join(codes),
                }
            )
    return rows


def runs(values):
    """Half-open intervals of consecutive True positions."""
    index = 0
    for val, group in groupby(values):
        size = sum(1 for _ in group)
        if val:
            yield index, index + size
        index += size


def external(data):
    rows = []
    schemes = (
        ("Leviticus", "tagged 3ms imperfect", "i"),
        ("Leviticus", "plus 3ms wayyiqtol or jussive", "iw"),
        ("Maimonides", "written yod at token start", "d"),
        ("Maimonides", "written yod including possible proclitics", "dp"),
    )
    for source, scheme, allowed in schemes:
        total = Counter()
        for r in data:
            if r["source"] != source:
                continue
            c = r["codes"]
            total["segments"] += 1
            total["words"] += len(c)
            total["marked"] += sum(x in allowed for x in c)
            total["pairs"] += len(c) - 1
            for a, b in runs(x in allowed for x in c):
                total["double"] += b - a - 1
                total["longest"] = max(total["longest"], b - a)
        rows.append(
            {
                "source": source,
                "rule": scheme,
                "segments": total["segments"],
                "words": total["words"],
                "marked": total["marked"],
                "percent": round(100 * total["marked"] / total["words"], 3),
                "adjacent_pairs": total["pairs"],
                "marked_adjacent_pairs": total["double"],
                "longest_run": total["longest"],
            }
        )
    return rows


def slots(line, join):
    groups = []
    for t in line.tokens:
        if (
            join
            and t.sep == ","
            and groups
            and not t.para_start
            and not groups[-1][-1].para_end
        ):
            groups[-1].append(t)
        else:
            groups.append([t])
    return groups


def voy(edition, joined):
    mode = edition + (" joined" if joined else " split")
    counts = defaultdict(Counter)
    worked = defaultdict(Counter)
    positives = []
    chains = []
    for page in ivtff.load(edition):
        section = page.section or "unassigned"
        for line in page.loci:
            reg = (
                PROSE
                if line.kind in ("P0", "P1")
                else "labels"
                if line.kind.startswith("L")
                else "other"
            )
            if not line.tokens:
                continue
            scopes = [
                (s, r) for s in ("all sections", section) for r in ("all loci", reg)
            ]
            groups = slots(line, joined)
            words = ["".join(t.text for t in g) for g in groups]
            clean = [all(t.clean for t in g) for g in groups]
            flags = [ok and w.startswith("qo") for ok, w in zip(clean, words)]
            total = Counter()
            for w, ok, flag, g in zip(words, clean, flags, groups):
                total["recorded"] += 1
                if not ok:
                    continue
                total["words"] += 1
                total["prefix"] += int(flag)
                total["internal"] += w.count("qo") - int(flag)
                if w in WORKED:
                    worked[w][
                        "in_prose"
                        if reg == PROSE
                        else "in_labels"
                        if reg == "labels"
                        else "in_other"
                    ] += 1
                    if line.ident == "f2v.2":
                        positives.append(
                            {
                                "mode": mode,
                                "locus": line.ident,
                                "zero_based_first_slot": g[0].index,
                                "word": w,
                                "initial_qo": int(flag),
                                "hannig_gloss": WORKED[w],
                            }
                        )
            for s in scopes:
                counts[s].update(total)
            if reg != PROSE:
                continue
            boundaries = (
                [0]
                + [
                    j
                    for j in range(1, len(groups))
                    if groups[j][0].sep == "-"
                    or groups[j][0].para_start
                    or groups[j - 1][-1].para_end
                ]
                + [len(groups)]
            )
            for a, b in pairwise(boundaries):
                eligible = sum(clean[i] and clean[i + 1] for i in range(a, b - 1))
                cs = [(i + a, j + a) for i, j in runs(flags[a:b])]
                for s in scopes:
                    counts[s]["pairs"] += eligible
                    counts[s]["double"] += sum(j - i - 1 for i, j in cs)
                    counts[s]["longest"] = max(
                        counts[s]["longest"], max((j - i for i, j in cs), default=0)
                    )
                for i, j in cs:
                    if j - i >= 3:
                        chains.append(
                            {
                                "mode": mode,
                                "section": section,
                                "locus": line.ident,
                                "first_original_slot": groups[i][0].index,
                                "last_original_slot": groups[j - 1][-1].index,
                                "length": j - i,
                                "words": " ".join(words[i:j]),
                            }
                        )
    summary = []
    for (section, register), c in sorted(counts.items()):
        summary.append(
            {
                "mode": mode,
                "section": section,
                "register": register,
                "recorded_slots": c["recorded"],
                "clean_words": c["words"],
                "prefix_qo": c["prefix"],
                "prefix_percent": round(100 * c["prefix"] / c["words"], 3)
                if c["words"]
                else "",
                "noninitial_qo_occurrences": c["internal"],
                "percent_of_qo_initial": round(
                    100 * c["prefix"] / (c["prefix"] + c["internal"]), 3
                )
                if c["prefix"] + c["internal"]
                else "",
                "prose_adjacent_pairs": c["pairs"],
                "prose_adjacent_qo_pairs": c["double"],
                "longest_prose_chain": c["longest"],
            }
        )
    assert {r["word"] for r in positives} == set(WORKED) and len(positives) == 2
    for r in positives:
        r.update(
            {k: worked[r["word"]][k] for k in ("in_prose", "in_labels", "in_other")}
        )
    return summary, positives, chains


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=HERE)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--refresh-controls",
        action="store_true",
        help="regenerate control codes from the named public editions",
    )
    group.add_argument(
        "--source-dir",
        type=Path,
        help="regenerate controls from local Lev.xml and deot.json",
    )
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    if args.source_dir:
        data = controls(
            (args.source_dir / "Lev.xml").read_bytes(),
            (args.source_dir / "deot.json").read_bytes(),
        )
    elif args.refresh_controls:
        data = controls(fetch(LEV), fetch(DEOT))
    else:
        data = read(HERE / "hebrew-codes.csv")
    write(out / "hebrew-codes.csv", data)
    if (
        hashlib.sha256((out / "hebrew-codes.csv").read_bytes()).hexdigest()
        != CODES_SHA256
    ):
        raise ValueError("Control codes differ from the audited release")
    write(out / "hebrew-summary.csv", external(data))
    summary = []
    pos = []
    chains = []
    for ed, join in (("IT", False), ("ZL", False), ("ZL", True)):
        s, p, c = voy(ed, join)
        summary.extend(s)
        pos.extend(p)
        chains.extend(c)
    write(out / "voynich-summary.csv", summary)
    write(out / "worked-examples.csv", pos)
    write(out / "adjacent-runs.csv", chains)


if __name__ == "__main__":
    main()
