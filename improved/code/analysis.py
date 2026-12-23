"""AI Assistance in Legal Analysis (Choi and Schwarcz 2025): from exam scores to Tables 1 and 2. Code written from the paper.

  python3 code/analysis.py data_folder out_folder [percentile=at_or_below|below] [draws=50000] [seed=20261223]
                                                  [sd=sample|population] [factor=yes|no]
                                                  [interval=bca|percentile] [draw=pairs|apart]

data_folder holds four files (layout in the README): class_2023.csv, exam_2022.csv, study.csv and, if known, time.csv.
Page numbers below are those of the journal, 73 J. Legal Educ. 384.
"""
import sys, os
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr

OPTIONS = {"percentile": "at_or_below", "draws": "50000", "seed": "20261223", "sd": "sample", "factor": "yes",
           "interval": "bca", "draw": "pairs"}
ALLOWED = {"percentile": ("at_or_below", "below"), "sd": ("sample", "population"), "factor": ("yes", "no"),
           "interval": ("bca", "percentile"), "draw": ("pairs", "apart")}
KEY = ["course", "part"]


def options(args):
    o = dict(OPTIONS)
    for a in args:
        k, _, v = a.partition("=")
        if k not in o or (k in ALLOWED and v not in ALLOWED[k]):
            raise SystemExit(f"unknown option: {a}")
        o[k] = v
    o["draws"], o["seed"] = int(o["draws"]), int(o["seed"])
    return o


def percentile(scores, group, rule="at_or_below"):
    """Share of the comparison group at or below (or strictly below) each score, times 100 (p. 398)."""
    s = np.asarray(scores, float)[:, None]; g = np.asarray(group, float)[None, :]
    return 100 * ((g <= s + 1e-9) if rule == "at_or_below" else (g < s - 1e-9)).mean(axis=1)


def correction(exam):
    """Points to add to a grade of 2023: mean first grade minus mean second grade of the 2022 essays graded twice (p. 396)."""
    r = exam.dropna(subset=["regrade"])
    if r.empty:
        return 0.0, np.nan, 0                    # multiple choice is graded by machine and has no second grade (p. 395)
    return float((r.score - r.regrade).mean()), float(spearmanr(r.score, r.regrade)[0]), len(r)


def table1(human, assisted, draws=50000, seed=20261223, sd="sample", interval="bca", draw="pairs"):
    """One column of Table 1 (p. 399). Students are drawn with replacement; the two percentiles of a student stay together
    (draw=apart draws them separately). Intervals: bias-corrected and accelerated (Efron 1987), or plain percentiles."""
    h, a = np.asarray(human, float), np.asarray(assisted, float)
    n = len(h); k = 1 if sd == "sample" else 0
    rng = np.random.default_rng(seed)
    def six(x, y):
        mx, my, sx, sy = x.mean(-1), y.mean(-1), x.std(-1, ddof=k), y.std(-1, ddof=k)
        return np.stack([mx, my, my - mx, sx, sy, sy - sx], -1)
    b = []
    for start in range(0, draws, 5000):
        size = (min(5000, draws - start), n); i = rng.integers(0, n, size)
        b.append(six(h[i], a[i if draw == "pairs" else rng.integers(0, n, size)]))
    b, v = np.concatenate(b), six(h, a)
    share = np.tile([[.025], [.975]], 6)
    if interval == "bca":
        less = ((b < v).sum(0) + .5 * (b == v).sum(0)) / draws
        z0 = norm.ppf(np.clip(less, .5 / draws, 1 - .5 / draws))
        keep = ~np.eye(n, dtype=bool)
        j = six(np.tile(h, (n, 1))[keep].reshape(n, n - 1), np.tile(a, (n, 1))[keep].reshape(n, n - 1))
        u = j.mean(0) - j; den = 6 * (u ** 2).sum(0) ** 1.5
        acc = np.divide((u ** 3).sum(0), den, out=np.zeros(6), where=den > 1e-9)
        z = z0 + norm.ppf(share); share = norm.cdf(z0 + z / (1 - acc * z))
    ends = np.array([np.quantile(b[:, q], share[:, q]) for q in range(6)])
    names = ["human mean", "assisted mean", "mean change", "human sd", "assisted sd", "sd change"]
    return pd.DataFrame({"row": names, "value": v, "low": ends[:, 0], "high": ends[:, 1], "students": n})


def read(folder, name, columns):
    d = pd.read_csv(os.path.join(folder, name), comment="#", dtype={"student": str, "writer": str})
    miss = [c for c in columns if c not in d]
    if miss:
        raise SystemExit(f"{name}: columns missing: {miss}")
    bad = d[[c for c in columns if c != "regrade"]].isna().any(axis=1)
    if bad.any():
        raise SystemExit(f"{name}: {int(bad.sum())} lines with an empty cell")
    return d


def run(folder, o):
    c23 = read(folder, "class_2023.csv", KEY + ["student", "score"])
    e22 = read(folder, "exam_2022.csv", KEY + ["score", "regrade"])
    st = read(folder, "study.csv", KEY + ["writer", "kind", "score"])
    if not st.kind.isin(["assisted", "ai"]).all():
        raise SystemExit("study.csv: kind must be assisted or ai")
    for d, name, by in ((c23, "class_2023.csv", KEY + ["student"]), (st, "study.csv", KEY + ["kind", "writer"])):
        if d.duplicated(by).any():
            raise SystemExit(f"{name}: a writer appears twice in one part of an exam")
    t1, t2, notes, pts = [], [], [], []
    for key, s in st.groupby(KEY, sort=False):
        real = c23[(c23[KEY] == key).all(axis=1)]; old = e22[(e22[KEY] == key).all(axis=1)]
        if real.empty or old.empty:
            raise SystemExit(f"{key}: no class scores of 2023 or no exams of 2022")
        f, rho, m = correction(old)
        if o["factor"] == "no":
            f = 0.0
        s = s.assign(pct=percentile(s.score + f, old.score, o["percentile"]))
        a = s[s.kind == "assisted"].merge(
            real.assign(human=percentile(real.score, real.score, o["percentile"]))[["student", "human"]],
            left_on="writer", right_on="student", how="left")
        if a.human.isna().any():
            raise SystemExit(f"{key}: a participant has no score in class_2023.csv")
        if len(a):
            t1.append(table1(a.human, a.pct, o["draws"], o["seed"], o["sd"], o["interval"], o["draw"]).assign(course=key[0], part=key[1]))
            pts.append(pd.DataFrame({"course": key[0], "part": key[1], "human": a.human, "gain": a.pct - a.human}))
        t2.append(s[s.kind == "ai"][KEY + ["writer", "pct"]])
        notes.append((*key, len(real), len(old), m, f, rho))
    notes = pd.DataFrame(notes, columns=KEY + ["class_2023", "exams_2022", "graded_twice", "correction", "spearman"])
    out = {"table1": pd.concat(t1), "table2": pd.concat(t2), "grading": notes, "points": pd.concat(pts)}
    if os.path.exists(os.path.join(folder, "time.csv")):       # minutes, p. 405
        t = read(folder, "time.csv", ["course", "student", "real", "assisted"])
        out["time"] = pd.concat([table1(g.real, g.assisted, o["draws"], o["seed"], o["sd"], o["interval"], o["draw"]).iloc[:3].assign(course=k)
                                 for k, g in t.groupby("course", sort=False)])
    return out


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    res = run(sys.argv[1], options(sys.argv[3:]))
    os.makedirs(sys.argv[2], exist_ok=True)
    for k, d in res.items():
        d.to_csv(os.path.join(sys.argv[2], k + ".csv"), index=False)
    print(res["table1"].round(1).to_string(index=False))
