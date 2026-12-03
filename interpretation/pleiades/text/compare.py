"""Find f68r3 label text at other exact addresses, separating three editorial readings."""

import argparse
import csv
import itertools
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "text-analysis"))
from lexicon.index import connect

SOURCE = "f68r3"
ANCHORS = {10: "companion star", 11: "seven-star cluster", 12: "connector"}
MODES = (("IT", "IT ordinary spaces"), ("ZL", "ZL split commas"), ("ZL", "ZL joined commas"))


@dataclass
class Unit:
    word: str
    options: set
    clean: bool
    start: int
    end: int
    sep: str


@dataclass
class Locus:
    panel: str
    id: str
    n: int
    kind: str
    section: str
    quire: int
    units: list

    @property
    def label(self):
        return self.kind.startswith("L")

    @property
    def group(self):
        if self.panel == SOURCE:
            return "source panel"
        if self.section == "zodiac":
            return "zodiac figure label" if self.kind == "Lz" else "zodiac other writing"
        if self.quire == 13:
            return {"Ln": "Q13 figure label", "Lt": "Q13 tube or tub label"}.get(
                self.kind, "Q13 other label" if self.label else "Q13 other writing"
            )
        return "elsewhere other label" if self.label else "elsewhere other writing"

    @property
    def strict_label(self):
        return (
            tuple(u.word for u in self.units)
            if self.units and all(u.clean and u.sep != "-" for u in self.units)
            else None
        )


def census(db, edition, mode):
    variants = defaultdict(set)
    for r in db.execute("SELECT locus,slot,word FROM alternatives WHERE edition=?", (edition,)):
        variants[r["locus"], r["slot"]].add(r["word"])
    slots = defaultdict(list)
    for r in db.execute(
        "SELECT * FROM occurrences WHERE edition=? ORDER BY edition_position", (edition,)
    ):
        word = r["word"]
        options = {
            w
            for w in ({word} | variants[r["locus"], r["slot"]])
            if w.isascii() and w.isalpha() and w.islower()
        }
        unit = Unit(word, options, bool(r["clean"]), r["slot"], r["slot"], r["sep"])
        line = slots[r["locus"]]
        if mode == "ZL joined commas" and unit.sep == "," and line:
            old = line[-1]
            old.word += unit.word
            old.options = {a + b for a, b in itertools.product(old.options, unit.options)}
            old.clean = old.clean and unit.clean
            old.end = unit.end
        else:
            line.append(unit)
    return [
        Locus(
            r["folio"],
            r["locus"],
            r["locus_no"],
            r["kind"],
            r["section"],
            r["quire"],
            slots[r["locus"]],
        )
        for r in db.execute(
            "SELECT l.*,f.section,f.quire FROM lines l JOIN folios f USING(edition,folio) WHERE edition=? ORDER BY line_order",
            (edition,),
        )
    ]


def label_order(mode, source, lines):
    panels = defaultdict(list)
    for line in lines:
        if line.label and line.panel != SOURCE:
            panels[line.panel].append(line)
    out = []
    for size in (2, 3):
        for start in range(10, 23 - size):
            expected = [source[k].strict_label for k in range(start, start + size)]
            hits = []
            for pg, label_lines in panels.items():
                for j in range(len(label_lines) - size + 1):
                    batch = label_lines[j : j + size]
                    if [l.strict_label for l in batch] == expected:
                        hits.append(" / ".join(l.id for l in batch))
            out.append(
                dict(
                    mode=mode,
                    source_loci=" / ".join(source[k].id for k in range(start, start + size)),
                    ordered_labels=" / ".join(" ".join(v) for v in expected),
                    tested_panels=len(panels),
                    tested_external_label_windows=sum(
                        max(0, len(v) - size + 1) for v in panels.values()
                    ),
                    matching_windows=len(hits),
                    matching_addresses=" | ".join(hits),
                )
            )
    return out


def scan(db, edition, mode):
    lines = census(db, edition, mode)
    source = {l.n: l for l in lines if l.panel == SOURCE}
    probes = {i: source[i].strict_label for i in range(10, 22)}
    queries = defaultdict(list)
    for i, seq in probes.items():
        queries[seq].append(("complete source locus", i))
    for word in probes[10]:
        if len(probes[10]) > 1:
            queries[(word,)].append(("companion component only", 10))
    lengths = {len(seq) for seq in queries}
    matches = []
    per_probe = defaultdict(Counter)
    whole = defaultdict(set)
    denominators = defaultdict(Counter)
    embedded = []
    for l in lines:
        strict = l.strict_label
        if l.label and strict:
            whole[strict].add(l.panel)
        dc = denominators[l.group]
        dc["loci"] += 1
        dc["slots"] += len(l.units)
        dc["clean_slots"] += sum(u.clean for u in l.units)
        dc["labels"] += l.label
        dc["clean_labels"] += int(l.label and strict is not None)
        for j, u in enumerate(l.units):
            for n in lengths:
                batch = l.units[j : j + n]
                if len(batch) != n or any(t.sep == "-" for t in batch[1:]):
                    continue
                main = tuple(t.word for t in batch)
                possible = set(itertools.product(*(t.options for t in batch)))
                obj = " ".join(main)
                for seq in sorted(queries.keys() & possible):
                    how = (
                        "clean first reading"
                        if seq == main and all(t.clean for t in batch)
                        else "flagged first reading" if seq == main else "alternative only"
                    )
                    for scope, i in queries[seq]:
                        if l.panel == SOURCE:
                            continue
                        data = dict(
                            mode=mode,
                            scope=scope,
                            source_locus=source[i].id,
                            source_role=ANCHORS.get(i, "neighboring star field"),
                            sequence=" ".join(seq),
                            reading=how,
                            group=l.group,
                            folio=l.panel,
                            locus=l.id,
                            kind=l.kind,
                            first_slot=batch[0].start,
                            last_slot=batch[-1].end,
                            first_reading=obj,
                            complete_target_label=int(l.label and len(l.units) == n),
                        )
                        matches.append(data)
                        ct = per_probe[scope, i, seq]
                        ct[how] += 1
                        if how == "clean first reading":
                            ct["whole_other_label"] += data["complete_target_label"]
                            ct["within_other_label"] += l.label
                            ct["zodiac_figure"] += l.kind == "Lz"
                            ct["q13_figure"] += l.quire == 13 and l.kind == "Ln"
                            ct["q13_tube"] += l.quire == 13 and l.kind == "Lt"
                            ct["q13_other_label"] += (
                                l.quire == 13 and l.label and l.kind not in ("Ln", "Lt")
                            )
            if l.panel != SOURCE:
                for i in (10, 11, 12):
                    needle = "".join(probes[i])
                    for opt in sorted(u.options):
                        if needle in opt and needle != opt:
                            embedded.append(
                                dict(
                                    mode=mode,
                                    source_locus=source[i].id,
                                    source_contiguous_letters=needle,
                                    matching_token=opt,
                                    folio=l.panel,
                                    locus=l.id,
                                    slot=u.start,
                                    clean=int(u.clean and u.word == opt),
                                )
                            )
    summaries = []
    for seq, roles in queries.items():
        for scope, i in roles:
            ct = per_probe[scope, i, seq]
            summaries.append(
                dict(
                    mode=mode,
                    scope=scope,
                    source_locus=source[i].id,
                    source_role=ANCHORS.get(i, "neighboring star field"),
                    sequence=" ".join(seq),
                    outside_panel_clean=ct["clean first reading"],
                    outside_panel_flagged=ct["flagged first reading"],
                    outside_panel_alt_only=ct["alternative only"],
                    within_any_other_label=ct["within_other_label"],
                    complete_other_label=ct["whole_other_label"],
                    zodiac_figure_label=ct["zodiac_figure"],
                    q13_figure_label=ct["q13_figure"],
                    q13_tube_label=ct["q13_tube"],
                    q13_other_label=ct["q13_other_label"],
                )
            )
    baselines = []
    for cohort, cohort_lines in [
        ("cluster + connector + companion", [source[k] for k in (10, 11, 12)]),
        ("other nine star labels on f68r3", [source[k] for k in range(13, 22)]),
        (
            "all other Ls star labels, leave own panel out",
            [l for l in lines if l.panel != SOURCE and l.kind == "Ls"],
        ),
    ]:
        retained = [l for l in cohort_lines if l.strict_label]
        hit = [l for l in retained if whole[l.strict_label] - {l.panel}]
        baselines.append(
            dict(
                mode=mode,
                cohort=cohort,
                source_loci=len(cohort_lines),
                clean_complete_loci=len(retained),
                exact_complete_label_on_another_panel=len(hit),
                distinct_matching_source_forms=len({l.strict_label for l in hit}),
                numerator_source_loci=" ".join(l.id for l in hit),
            )
        )
    return dict(
        summary=summaries,
        matches=matches,
        baseline=baselines,
        order=label_order(mode, source, lines),
        coverage=[dict(mode=mode, group=k, **v) for k, v in sorted(denominators.items())],
        substring=embedded,
    )


def run(out):
    tables = defaultdict(list)
    with connect() as db:
        for ed, mode in MODES:
            for name, rows in scan(db, ed, mode).items():
                tables[name] += rows
    out.mkdir(parents=True, exist_ok=True)
    for name, rows in tables.items():
        fields = (
            list(rows[0])
            if rows
            else [
                "mode",
                "source_locus",
                "source_contiguous_letters",
                "matching_token",
                "folio",
                "locus",
                "slot",
                "clean",
            ]
        )
        with (out / (name + ".csv")).open("w", encoding="utf8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=HERE)
    run(p.parse_args().output)
