"""Tests of the code on made-up files. No number from these files means anything; only passed or failed is written.
   python3 test/run_tests.py   ->  test/RESULT.txt"""
import os, sys, tempfile, shutil, subprocess
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(HERE, "..", "code"); sys.path.insert(0, CODE)
import analysis as A, from_figures as F
HEAD = "# MADE UP, FOR EXECUTION ONLY\n"
res = []


def check(name, ok):
    res.append((name, bool(ok)))


def save(d, folder, name):
    with open(os.path.join(folder, name), "w") as f:
        f.write(HEAD); d.to_csv(f, index=False)


def make(folder, rng):
    c, e, s = [], [], []
    for course, part, n23, n22, m, top in (("intro", "mc", 90, 70, 25, 15), ("intro", "essay", 90, 70, 25, 53), ("insurance", "essay", 40, 45, 14, 50)):
        real = rng.integers(3, top + 1, n23); old = rng.integers(3, top - 1, n22).astype(float)
        c += [(course, part, f"s{i}", v) for i, v in enumerate(real)]
        re = np.full(n22, np.nan)
        if part == "essay":
            re[:m] = old[:m] - 2                                         # graded 2 points harder the second time
        e += [(course, part, v, r) for v, r in zip(old, re)]
        s += [(course, part, f"s{i}", "assisted", top if part == "mc" else rng.integers(3, top - 2)) for i in range(m)]
        s += [(course, part, w, "ai", v) for w, v in (("basic", 4), ("grounded", top))]
    save(pd.DataFrame(c, columns=["course", "part", "student", "score"]), folder, "class_2023.csv")
    save(pd.DataFrame(e, columns=["course", "part", "score", "regrade"]), folder, "exam_2022.csv")
    save(pd.DataFrame(s, columns=["course", "part", "writer", "kind", "score"]), folder, "study.csv")
    save(pd.DataFrame([("intro", f"s{i}", 74, 60 + i % 5) for i in range(20)], columns=["course", "student", "real", "assisted"]), folder, "time.csv")


def fails(folder, o):
    try:
        A.run(folder, o); return False
    except SystemExit:
        return True


rng = np.random.default_rng(7); tmp = tempfile.mkdtemp()
try:
    make(tmp, rng); o = A.options(["draws=4000"]); r = A.run(tmp, o)
    t = r["table1"].set_index(["course", "part", "row"]).sort_index(); g = r["grading"].set_index(["course", "part"])
    check("planted grading difference comes back as the correction", np.isclose(g.loc[("intro", "essay"), "correction"], 2) and np.isclose(g.loc[("insurance", "essay"), "correction"], 2))
    check("no correction for multiple choice", g.loc[("intro", "mc"), "correction"] == 0)
    check("same order in both gradings gives a rank correlation of 1", np.isclose(g.loc[("intro", "essay"), "spearman"], 1))
    check("a perfect score gives 100", np.isclose(t.loc[("intro", "mc", "assisted mean"), "value"], 100) and r["table2"].pct.max() == 100)
    # second calculation, by loops
    c, e, s = (pd.read_csv(os.path.join(tmp, f), comment="#") for f in ("class_2023.csv", "exam_2022.csv", "study.csv"))
    ok = True
    for (k, p), q in s[s.kind == "assisted"].groupby(["course", "part"]):
        cc = c[(c.course == k) & (c.part == p)]; ee = e[(e.course == k) & (e.part == p)]
        add = 2 if p == "essay" else 0; hh, aa = [], []
        for _, w in q.iterrows():
            own = cc[cc.student == w.writer].score.iloc[0]
            hh.append(100 * sum(z <= own for z in cc.score) / len(cc)); aa.append(100 * sum(z <= w.score + add + 1e-9 for z in ee.score) / len(ee))
        mean = lambda z: sum(z) / len(z); sd = lambda z: (sum((y - mean(z)) ** 2 for y in z) / (len(z) - 1)) ** .5
        want = [mean(hh), mean(aa), mean(aa) - mean(hh), sd(hh), sd(aa), sd(aa) - sd(hh)]
        ok &= np.allclose(t.loc[(k, p)].value[["human mean", "assisted mean", "mean change", "human sd", "assisted sd", "sd change"]], want)
    check("Table 1 values equal a second calculation", ok)
    check("time table", np.isclose(r["time"].value.iloc[2], 62 - 74))
    b = A.run(tmp, A.options(["draws=500", "percentile=below"]))["table1"]
    b, u = b[b.row == "assisted mean"], r["table1"][r["table1"].row == "assisted mean"]
    check("strict rule gives lower essay percentiles and never higher ones", (b.value.values <= u.value.values).all()
          and (b.value.values < u.value.values)[(b.part == "essay").values].all())
    f = A.run(tmp, A.options(["draws=500", "factor=no"]))["table1"].set_index(["course", "part", "row"])
    check("without the correction only the essays move", f.loc[("intro", "mc", "assisted mean"), "value"] == t.loc[("intro", "mc", "assisted mean"), "value"] and f.loc[("intro", "essay", "assisted mean"), "value"] < t.loc[("intro", "essay", "assisted mean"), "value"])
    # intervals against scipy
    h, a = rng.uniform(0, 100, 30), rng.beta(5, 1, 30) * 100
    for m, sm in (("bca", "BCa"), ("percentile", "percentile")):
        x = A.table1(h, a, draws=60000, interval=m).set_index("row")
        sd = lambda v, axis=-1: np.std(v, axis=axis, ddof=1)
        for row, data, fn in (("assisted mean", (a,), np.mean), ("assisted sd", (a,), sd), ("human sd", (h,), sd),
                              ("mean change", (h, a), lambda u, v, axis=-1: np.mean(v - u, axis=axis)),
                              ("sd change", (h, a), lambda u, v, axis=-1: sd(v, axis) - sd(u, axis))):
            z = stats.bootstrap(data, fn, paired=len(data) > 1, vectorized=True, n_resamples=60000, method=sm, random_state=1, batch=5000).confidence_interval
            check(f"interval equals scipy, {m}, {row}", abs(x.loc[row, "low"] - z.low) < .35 and abs(x.loc[row, "high"] - z.high) < .35)
    check("same seed, same result", A.table1(h, a, draws=2000).equals(A.table1(h, a, draws=2000)))
    # bad files are refused
    s2 = s.copy(); s2.loc[0, "writer"] = "nobody"; save(s2, tmp, "study.csv"); check("participant without a class score is refused", fails(tmp, o))
    save(pd.concat([s, s.iloc[:1]]), tmp, "study.csv"); check("a writer listed twice is refused", fails(tmp, o))
    s2 = s.copy(); s2["score"] = s2.score.astype(float); s2.loc[3, "score"] = np.nan; save(s2, tmp, "study.csv"); check("an empty score is refused", fails(tmp, o))
    s2 = s.copy(); s2.loc[0, "kind"] = "x"; save(s2, tmp, "study.csv"); check("an unknown kind is refused", fails(tmp, o))
    try:
        A.options(["percentile=other"]); check("an unknown option is refused", False)
    except SystemExit:
        check("an unknown option is refused", True)
    save(s, tmp, "study.csv")
    p = subprocess.run([sys.executable, os.path.join(CODE, "analysis.py"), tmp, os.path.join(tmp, "o"), "draws=500"], capture_output=True)
    check("the command line writes its four tables and the time table", p.returncode == 0 and len(os.listdir(os.path.join(tmp, "o"))) == 5)
    # hidden students: a known number per value comes back from a density curve
    v = np.array([5., 26, 31, 46, 67, 85, 99]); n = np.array([2, 3, 1, 4, 6, 2, 3]); x = np.linspace(5, 99, 300)
    y = F.density(np.repeat(v, n), x) + rng.normal(0, 1e-5, 300); seen = np.array([2, 2, 1, 3, 3, 1, 2])
    check("students per value come back from the curve", F.fit(v, seen, 7, x, y)[0][1] == tuple(n - seen))
    q = F.rival_gains(np.array([0., 10]), np.array([1, 1]), [(0, (1, 0)), (1, (0, 1))], np.array([50., 80]), np.array([1, 1]), [(0, (0, 1)), (2, (1, 0))])
    check("gains under the next best placements", [z[:2] for z in q] == [("human", 1), ("ai", 2)] and np.allclose([z[2] for z in q], [70 - 20 / 3, 60 - 10 / 3]))
    w = F.joint([1, 1], [2, 0], [0, 0, 1], [0, 1, 0]); check("placing on the dots respects both scores", w == [(1, 0, 1)])
    check("impossible placement gives none", F.joint([1, 0], [0, 1], [0, 1], [0, 1]) == [])
    check("values apart by reading error only are joined", len(F.distinct(np.array([5.46, 5.47, 26.5]))[0]) == 2)
finally:
    shutil.rmtree(tmp)
bad = [n for n, k in res if not k]
txt = "MADE UP FILES, FOR EXECUTION ONLY\n" + "\n".join(("passed  " if k else "FAILED  ") + n for n, k in res) + f"\n{len(res) - len(bad)} of {len(res)} passed\n"
open(os.path.join(HERE, "RESULT.txt"), "w").write(txt); print(txt); sys.exit(bool(bad))
