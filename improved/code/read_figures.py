"""Read the students' points (Figures 15, 16, 17 and 4) and the density curves (Figures 5, 6, 7) off the published PDF.

  python3 code/read_figures.py paper.pdf out_folder

Writes points.csv (exam, human, gain; one line per dot that can be told apart) and curves.csv (exam, group, x, density).
The figures are images placed in the PDF. Scales are set on the tick strokes of the axes. The vertical lines that mark the
means in Figures 5 to 7 are not read: the columns of the image next to them are left out.
"""
import sys, os
import numpy as np, pandas as pd, fitz
from scipy import ndimage as nd

# exam: (page, place on the page from top, x tick values, y tick values)
DOTS = {"mc": (35, 0, [25, 50, 75, 100], [100, 75, 50, 25, 0]),
        "essay": (35, 1, [0, 25, 50, 75, 100], [50, 0, -50]),
        "insurance": (36, 0, [0, 25, 50, 75, 100], [50, 0, -50]),
        "all": (19, 0, [0, 25, 50, 75, 100], [100, 50, 0, -50])}
CURVES = {"mc": (21, 0, [25, 50, 75, 100], [.03, .02, .01, 0]),
          "essay": (22, 0, [0, 25, 50, 75, 100], [.01, .005, 0]),
          "insurance": (22, 1, [0, 25, 50, 75, 100], [.01, .005, 0])}


def image(doc, page, k):
    p = doc[page - 1]
    ims = sorted((p.get_image_rects(i[0])[0].y0, i[0]) for i in p.get_images(full=True) if i[2] > 1000)
    pix = fitz.Pixmap(doc, ims[k][1])
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)
    return a[..., :3].astype(int).mean(axis=2)


def runs(mask):
    """Centres of the runs of True."""
    lab, n = nd.label(mask)
    return [float(np.mean(np.flatnonzero(lab == i))) for i in range(1, n + 1)]


def scale(pos, val):
    if len(pos) != len(val):
        raise SystemExit(f"axis ticks: {len(pos)} found, {len(val)} expected")
    b, a = np.polyfit(pos, val, 1)
    if np.max(np.abs(a + b * np.array(pos) - val)) > 0.004 * abs(val[-1] - val[0]):
        raise SystemExit("axis ticks are not evenly spaced")
    return lambda z: a + b * np.asarray(z)


def panel(g):
    """The frame of a figure with a white panel (Figures 4 and 15 to 17)."""
    d = g < 110
    cols = np.flatnonzero(d.mean(axis=0) > .85); rows = np.flatnonzero(d.mean(axis=1) > .85)
    return cols.min(), cols.max(), rows.min(), rows.max()


def dots(g, xt, yt):
    l, r, t, b = panel(g)
    fx = scale(runs((g[b + 4:b + 8, :] < 130).all(axis=0)), xt)
    fy = scale(runs((g[:, l - 8:l - 4] < 130).all(axis=1)), yt)
    m = g < 75
    m[:t + 5] = m[b - 4:] = False; m[:, :l + 5] = m[:, r - 4:] = False
    yy, xx = np.mgrid[-6:7, -6:7]
    core = nd.binary_erosion(m, xx ** 2 + yy ** 2 <= 36)
    lab, n = nd.label(core, np.ones((3, 3)))
    c = np.array(nd.center_of_mass(core, lab, range(1, n + 1)))
    size = nd.sum(core, lab, range(1, n + 1))
    return fx(c[:, 1]), fy(c[:, 0]), size


def curves(g, xt, yt):
    """Heights of the two density curves, column by column. Where a vertical line crosses the fill, the column is skipped."""
    h, w = g.shape
    left = next(x for x in range(20, w) if abs(g[:, x] - 226).min() < 2 and (abs(g[:, x] - 226) < 2).sum() > h / 4)
    bottom = max(y for y in range(h) if (abs(g[y, :] - 226) < 2).sum() > w / 3)
    xpos = runs((g[bottom + 2:bottom + 5, left:] < 130).all(axis=0)); xpos = [q + left for q in xpos]
    ypos = runs((g[:, left - 5:left - 2] < 130).all(axis=1))
    fx, fy = scale(xpos, xt), scale(ypos, yt)
    base = ypos[-1]; out = []
    for x in range(left, w):
        c = g[:, x]
        foot = c[int(base) - 12:int(base) - 6]
        if abs(foot - 125).max() < 6:                      # only the human curve has any height here
            dark = nd.find_objects(nd.label(c[:int(base) - 6] < 62)[0])
            if len(dark) == 1:
                y = np.arange(dark[0][0].start - 2, dark[0][0].stop + 2); z = np.clip(73 - c[y], 0, None)
                out.append(("human", fx(x), fy((y * z).sum() / z.sum())))
            continue
        if not (abs(c[int(base) - 12:int(base) - 3] - 73).max() < 6):
            continue                                       # not under both curves, or on a vertical line
        fill = [y for y in range(0, int(base) - 3) if c[y] < 135]
        if not fill:
            continue
        dark = [r for r in nd.find_objects(nd.label(c[:int(base) - 3] < 62)[0])]
        if len(dark) != 2:
            continue                                       # the curves cross, or something else is drawn here
        mid = []
        for r in dark:                                     # centre of the stroke, weighted by its darkness
            y = np.arange(r[0].start - 2, r[0].stop + 2); z = np.clip(73 - c[y], 0, None)
            mid.append((y * z).sum() / z.sum())
        between = c[dark[0][0].stop + 2:dark[1][0].start - 2]
        if len(between) < 4:
            continue
        shade = np.median(between)
        top = "human" if abs(shade - 125) < 8 else "ai" if abs(shade - 95) < 8 else None
        if top is None:
            continue
        out += [(top, fx(x), fy(mid[0])), ("ai" if top == "human" else "human", fx(x), fy(mid[1]))]
    return out


def main(pdf, out):
    os.makedirs(out, exist_ok=True)
    doc = fitz.open(pdf); rows = []
    for e, (pg, k, xt, yt) in DOTS.items():
        x, y, s = dots(image(doc, pg, k), xt, yt)
        rows += [(e, round(a, 3), round(b, 3), int(z)) for a, b, z in sorted(zip(x, y, s))]
    pts = pd.DataFrame(rows, columns=["exam", "human", "gain", "core_pixels"])
    pts.to_csv(os.path.join(out, "points.csv"), index=False)
    print(pts.groupby("exam").size().to_string())
    rows = [(e, grp, round(float(a), 3), round(float(b), 7)) for e, (pg, k, xt, yt) in CURVES.items()
            for grp, a, b in curves(image(doc, pg, k), xt, yt)]
    cur = pd.DataFrame(rows, columns=["exam", "group", "x", "density"])
    cur.to_csv(os.path.join(out, "curves.csv"), index=False)
    print(cur.groupby(["exam", "group"]).x.agg(["size", "min", "max"]).to_string())
    return pts, cur


if __name__ == "__main__":
    main(*sys.argv[1:3])
