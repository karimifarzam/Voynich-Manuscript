"""Rebuild item measurements from the tracked PDF, landmark coordinates and IT edition."""
import argparse
import csv
import hashlib
import io
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import pymupdf
from scipy import ndimage

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent))
import distance
import ivtff

EXPECTED_PDF = "4a74ebc44b92b09b93c1461974b1c432b7a62f30bd80ef89bba9517c4bf8224b"
THRESHOLDS = (16, 24, 32)


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def write(path, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def native_images(names):
    source = ROOT / "inputs/facsimile/Voynich_Manuscript.pdf"
    with source.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != EXPECTED_PDF:
            raise ValueError("The registered facsimile differs")
    images = {}
    with pymupdf.open(source) as pdf:
        for scan in read(ROOT / "inputs/facsimile/scan-register.csv"):
            name = scan["folio_or_panels"]
            if name in names:
                page = pdf[int(scan["pdf_page"]) - 1]
                xref = page.get_images()[0][0]
                data = pdf.extract_image(xref)["image"]
                images[name] = Image.open(io.BytesIO(data)).convert("RGB")
    return images


def edge(box, end=False):
    _, x, y, width, height = box
    return np.array([x + end * width, y + 0.71 * height, 1])


def transform(landmark, lines, located, size):
    ends = [(lines[0], 0), (lines[0], -1), (lines[-1], 0), (lines[-1], -1)]
    source = [edge(located[id(line.tokens[i])], i == -1) for line, i in ends]
    names = ("first_left", "first_right", "last_left", "last_right")
    survey_size = [int(landmark["survey_width"]), int(landmark["survey_height"])]
    survey = [[int(landmark[n + "_x"]), int(landmark[n + "_y"])] for n in names]
    target = np.array(survey) * np.array(size) / survey_size
    return np.linalg.lstsq(source, target, rcond=None)[0]


def digest(prefix, row):
    identity = [row["folio"], row["line"], row["left_ordinal"]]
    return hashlib.sha256((prefix + str(identity)).encode()).hexdigest()


def choose(landmarks, images):
    pages = {page.name: page for page in ivtff.load("IT")}
    boxes = distance.load_boxes()
    neutral = {(r["ending"], r["opening"]) for r in read(HERE.parent / "pair-gaps.csv")
               if r["edition"] == "IT" and abs(float(r["log2_observed_over_expected"])) <= 0.25}
    by_folio = {r["folio"]: r for r in landmarks}
    selected, inventory = [], []
    for folio, page in pages.items():
        if folio not in boxes:
            continue
        lines = [line for line in page.loci if line.kind in ("P0", "P1")]
        located, _ = distance.align([page], boxes)
        ordinal = {word: i for i, word in enumerate(boxes[folio])}
        affine = None
        if folio in by_folio:
            affine = transform(by_folio[folio], lines, located, images[folio].size)
        groups = defaultdict(list)
        counts = dict(favoured=0, avoided=0, r_q=0, y_a=0, neutral=0)
        for line in lines:
            for left, right in zip(line.tokens, line.tokens[1:]):
                if not (right.sep == "." and left.clean and right.clean):
                    continue
                a, b = located.get(id(left)), located.get(id(right))
                if a is None or b is None or ordinal[b] != ordinal[a] + 1:
                    continue
                pair = ivtff.last_unit(left.text), ivtff.first_unit(right.text)
                if pair == ("y", "q"):
                    group = "favoured"
                elif pair in (("r", "q"), ("y", "a")):
                    group = "avoided"
                    counts["_".join(pair)] += 1
                elif pair in neutral:
                    group = "neutral"
                else:
                    continue
                counts[group] += 1
                if affine is None:
                    continue
                middle = ((edge(a, True) @ affine) + (edge(b) @ affine)) / 2
                groups[group].append(dict(folio=folio, line=line.number,
                    left_ordinal=left.index+1, right_ordinal=right.index+1,
                    left=left.text, right=right.text, ending=pair[0], opening=pair[1],
                    edge_class=group, box_gap=b[1] - a[1] - a[3],
                    proposed_x=round(middle[0]), proposed_y=round(middle[1]),
                    native_height=images[folio].height))
        inventory.append(dict(folio=folio, **counts))
        count = min(counts[k] for k in ("favoured", "avoided", "neutral"))
        for group in groups.values():
            selected.extend(sorted(group, key=lambda row: digest("vu20261201", row))[:count])
    totals = {k:sum(r[k] for r in inventory) for k in counts}
    reported = [dict(folio="all eligible", **totals)]
    reported.extend(r for r in inventory if r["folio"] in by_folio)
    return sorted(selected, key=lambda row: digest("mask-1", row)), reported


def blank_interval(image, x, y, threshold):
    """A horizontal valley flanked by ink in a thin band near the estimated body."""
    scale = image.height / 1536
    pad = round(36 * scale)
    tile = np.array(image.crop((x-pad, y-pad, x+pad+1, y+pad+1)).convert("L"), dtype=float)
    window = max(7, round(19 * scale)) | 1
    background = ndimage.percentile_filter(tile, 80, size=window)
    ink = background - tile > threshold
    labels, _ = ndimage.label(ink, structure=np.ones((3, 3), int))
    ink &= np.bincount(labels.ravel())[labels] >= max(2, round(4 * scale**2))
    radius = round(25 * scale)
    horizontal_mass = ink[:, pad-radius:pad+radius+1].mean(axis=1)
    search = np.arange(pad-round(6*scale), pad+round(6*scale)+1)
    center_y = int(round(np.average(search, weights=horizontal_mass[search] + .002)))
    half = max(1, round(2.5*scale))
    band = ink[center_y-half:center_y+half+1].any(axis=0)
    # Only bounded runs are eligible. A missing run does not establish ink contact.
    occupied = np.flatnonzero(band)
    possible = []
    for left, right in zip(occupied, occupied[1:]):
        if right - left < 2:
            continue
        a, b = left+1, right-1
        off = max(a-pad, pad-b, 0)
        if off <= round(5*scale):
            possible.append((off, abs((a+b)/2-pad), a, b))
    y_native = y + center_y - pad
    if not possible:
        return y_native, "", "", ""
    _, _, a, b = min(possible)
    return y_native, int(x-pad+a-1), int(x-pad+b+1), int(b-a+1)


def draw_sheets(path, records, images):
    path.mkdir(parents=True, exist_ok=True)
    for i, record in enumerate(records):
        if i % 12 == 0:
            sheet = Image.new("RGB", (801, 564), "white")
        image = images[record["folio"]]
        scale = image.height / 1536
        hw, hh = int(130*scale)//2, int(52*scale)//2
        x, y = record["proposed_x"], record["proposed_y"]
        tile = image.crop((x-hw,y-hh,x+hw,y+hh)).resize((260,100))
        ox, oy = i%3*267+3, (i%12)//3*141+20
        sheet.paste(tile,(ox,oy))
        draw = ImageDraw.Draw(sheet)
        by = oy+round((record["band_y24"]-y+hh)*100/(2*hh))
        draw.line((ox+130,oy-6,ox+130,oy+2), fill="red", width=2)
        draw.line((ox,by,ox+5,by), fill="red", width=2)
        for key in ("ink_left24","ink_right24"):
            if record[key] != "":
                px = ox+round((record[key]-x+hw)*260/(2*hw))
                for dy in (-14,8):
                    draw.line((px,by+dy,px,by+dy+6),fill="#157160",width=2)
        status = "" if record["gap24"] != "" else " no valley"
        draw.text((ox+3,oy+101),f"{i+1:03}{status}",fill="black")
        if i%12 == 11 or i+1 == len(records):
            sheet.save(path/f"review-{i//12:02}.png")
    # Validation display. The intended second-to-third gap is never marked.
    checks = read(HERE/"heldout-landmarks.csv")
    sheet = Image.new("RGB",(760,85*len(checks)),"white")
    draw = ImageDraw.Draw(sheet)
    for i,r in enumerate(checks):
        x,y,w,h = (int(r[k]) for k in ("crop_x","crop_y","crop_w","crop_h"))
        tile = images[r["folio"]].crop((x,y,x+w,y+h)).resize((720,64))
        top=i*85
        sheet.paste(tile,(25,top))
        draw.text((0,top+22),str(i+1),fill="black")
        for tick in range(0,721,20):
            draw.line((25+tick,top+64,25+tick,top+68),fill="black")
            if tick%40==0:
                draw.text((21+tick,top+67),str(tick),fill="black")
    sheet.save(path/"heldout-lines.png")

    # Small audit plate, chosen after inspection to illustrate the decision criteria.
    example_ids = (14, 38, 66, 97, 17, 28, 35, 48)
    plate = Image.new("RGB", (4*267,2*141),"white")
    for j,idx in enumerate(example_ids):
        n = idx-1
        with Image.open(path/f"review-{n//12:02}.png") as source:
            x,y = n%3*267,(n%12)//3*141
            plate.paste(source.crop((x,y,x+267,y+141)),(j%4*267,j//4*141))
    plate.save(path/"review-examples.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sheets", type=Path, help="optional anonymized inspection sheets")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    landmarks = read(HERE/"registration.csv")
    images = native_images({r["folio"] for r in landmarks})
    output = []
    selected, inventory = choose(landmarks, images)
    write(args.output/"eligible.csv", inventory)
    for i,row in enumerate(selected, 1):
        vals = dict(blind_id=i, **row)
        for threshold in THRESHOLDS:
            result = blank_interval(images[row["folio"]], row["proposed_x"], row["proposed_y"], threshold)
            for col,val in zip(("band_y","ink_left","ink_right","gap"),result):
                vals[col+str(threshold)]=val
        output.append(vals)
    write(args.output/"measurements.csv", output)
    if args.sheets:
        draw_sheets(args.sheets, output, images)


if __name__ == "__main__":
    main()
