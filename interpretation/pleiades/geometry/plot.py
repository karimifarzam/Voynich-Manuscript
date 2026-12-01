"""Draw the registered star centres and two astronomical templates at equal diameter."""
import argparse
from itertools import combinations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from compare import HERE, rows, sky_vec


def projection(stars):
    # Orthographic tangent plane at the average line of sight, north up, east left.
    vectors = np.array([sky_vec(s) for s in stars])
    center = vectors.mean(axis=0)
    center /= np.linalg.norm(center)
    east = np.cross([0, 0, 1], center)
    east /= np.linalg.norm(east)
    north = np.cross(center, east)
    return np.column_stack((-vectors @ east, vectors @ north))


def panel(ax, xy, photo=None):
    pairs = [(np.linalg.norm(xy[a]-xy[b]), a, b) for a, b in combinations(range(len(xy)), 2)]
    diameter, a, b = max(pairs)
    _, c, d = min(pairs)
    mid = (xy.max(axis=0) + xy.min(axis=0)) / 2
    if photo is not None:
        ax.imshow(photo, extent=(-.5, photo.width-.5, -photo.height+.5, .5))
    else:
        ax.scatter(*xy.T, s=35, color="#252f32", zorder=3)
    ax.plot(*xy[[a,b]].T, color="#376073", ls="--", lw=1.6, zorder=4)
    ax.plot(*xy[[c,d]].T, color="#a1371c", lw=3, zorder=5)
    if photo is not None:
        ax.scatter(*xy.T, s=25, facecolors="none", edgecolors="#263538", lw=1, zorder=6)
    ax.set_xlim(mid[0]-.63*diameter, mid[0]+.63*diameter)
    ax.set_ylim(mid[1]-.63*diameter, mid[1]+.63*diameter)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color("#c6cfcb")


def build(out):
    drawn = rows(HERE / "drawing.csv")
    xy = np.array([(float(r["x_px"]),-float(r["y_px"])) for r in drawn])
    stars = rows(HERE / "stars.csv")
    sisters = [s for s in stars if s["name"] not in ("Atlas","Pleione")]
    brightest = sorted(stars, key=lambda s: float(s["vmag"]))[:7]
    scores = rows(HERE / "results.csv")
    fig, axes = plt.subplots(1,3, figsize=(9,3.9))
    fig.subplots_adjust(top=.79,bottom=.22,left=.035,right=.965,wspace=.12)
    fig.text(.035,.925,"How close are the two closest stars?",fontsize=18,fontweight="bold",color="#243b3c")
    photo = Image.open(HERE.parent / "images/yale-f68r3.jpg")
    panel(axes[0], xy, photo)
    for ax, table in zip(axes[1:], (sisters, brightest), strict=True):
        panel(ax, projection(table))
    names = ("Voynich f68r3", "Seven traditional sisters", "Brightest seven of nine")
    for ax, name, score in zip(axes, names, scores, strict=True):
        ax.set_title(name, fontsize=10, loc="left", fontweight="bold", pad=7)
        ax.set_xlabel(f"Closest / farthest = {float(score['min_over_max']):.2f}",fontsize=10,labelpad=8)
    fig.text(.035,.08,"Solid line: closest pair. Dashed line: farthest pair. Panels have equal group diameter.",fontsize=9)
    fig.text(.035,.035,"Sources: Yale, Beinecke MS 408, f68r3; Yale Bright Star Catalogue, 5th revised edition, J2000 positions.",fontsize=8,color="#4e5b5a")
    fig.savefig(out, dpi=155, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default=HERE / "star-spacing.png")
    build(parser.parse_args().output)
