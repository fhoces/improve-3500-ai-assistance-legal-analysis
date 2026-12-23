"""Table 1 from the students' points drawn in the paper's figures.

  python3 code/from_figures.py out/fig inputs/printed_table1.csv out

Step 1: how many students stand behind each dot. Only the density curves are used, never Table 1 or the drawn means.
Step 2: Table 1 with the functions of analysis.py. Step 3: comparison with the printed table.
What is read off the figures stays in the first folder (students_per_dot.csv); the last folder gets results only.
"""
import sys, os, itertools
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from analysis import table1

STUDENTS = {"mc": 32, "essay": 32, "insurance": 16}               # p. 393


def bandwidth(v):
    """R's default for density(), bw.nrd0."""
    q = np.subtract(*np.percentile(v, [75, 25])) / 1.34
    return .9 * min(np.std(v, ddof=1), q) * len(v) ** -.2


def density(v, x):
    b = bandwidth(v)
    return np.exp(-.5 * ((x[:, None] - v) / b) ** 2).sum(axis=1) / (len(v) * b * np.sqrt(2 * np.pi))


def distinct(v, gap=.3):
    """Values that differ by reading error only become one value."""
    o = np.argsort(v); lab = np.empty(len(v), int); lab[o] = np.r_[0, np.cumsum(np.diff(v[o]) > gap)]
    return np.array([v[lab == i].mean() for i in range(lab.max() + 1)]), lab


def additions(k, bins):
    """All ways to put k more students on the given number of values."""
    for c in itertools.combinations(range(k + bins - 1), bins - 1):
        yield np.diff(np.r_[-1, c, k + bins - 1]) - 1


def fit(values, seen, k, x, y):
    """Every allocation with its root mean square gap to the drawn curve, best first."""
    r = []
    for e in additions(k, len(values)):
        r.append((np.sqrt(np.mean((density(np.repeat(values, seen + e), x) - y) ** 2)), tuple(int(i) for i in e)))
    return sorted(r)


def rival_gains(h, seen_h, fits_h, a, seen_a, fits_a, k=2):
    """Mean change under the k next best placements of each score, the other score at its best: (score, gap, gain)."""
    m = lambda v, seen, e: float(np.average(v, weights=seen + np.array(e)))
    bh, ba = m(h, seen_h, fits_h[0][1]), m(a, seen_a, fits_a[0][1])
    return [("human", r, ba - m(h, seen_h, e)) for r, e in fits_h[1:k + 1]] + [("ai", r, m(a, seen_a, e) - bh) for r, e in fits_a[1:k + 1]]


def joint(rows, cols, hx, ax):
    """All ways to put the added students on the visible dots, given the additions by value of each score."""
    cells = list(zip(hx, ax)); out = []
    def go(i, r, c, got):
        if i == len(cells):
            if not any(r) and not any(c):
                out.append(tuple(got))
            return
        a, b = cells[i]
        for q in range(min(r[a], c[b]) + 1):
            r[a] -= q; c[b] -= q; go(i + 1, r, c, got + [q]); r[a] += q; c[b] += q
    go(0, list(rows), list(cols), [])
    return out


def main(figs, printed, out):
    P = pd.read_csv(os.path.join(figs, "points.csv")); C = pd.read_csv(os.path.join(figs, "curves.csv"))
    log, tabs, alloc, data = [], [], [], {}
    for e, n in STUDENTS.items():
        p = P[P.exam == e]; h, hx = distinct(p.human.values); a, ax = distinct((p.human + p.gain).values)
        cur = {g: C[(C.exam == e) & (C.group == g)] for g in ("human", "ai")}
        k = n - len(p); log.append(f"{e}: {len(p)} dots for {n} students, {k} hidden")
        if k < 0:
            raise SystemExit("more dots than students")
        if k == 0:
            for g, v in (("human", p.human.values), ("ai", (p.human + p.gain).values)):
                d = density(v, cur[g].x.values) - cur[g].density.values
                log.append(f"  {g} curve: largest gap {abs(d).max() / cur[g].density.max():.2%} of its height")
            H, A = p.human.values, (p.human + p.gain).values
        else:
            best = {}
            for g, v, lab in (("human", h, hx), ("ai", a, ax)):
                best[g] = f = fit(v, np.bincount(lab), k, cur[g].x.values, cur[g].density.values)
                top = cur[g].density.max()
                log.append(f"  {g}: {len(v)} different values, {len(f)} placements tried")
                for i, (r, z) in enumerate(f[:4], 1):
                    log.append(f"    placement {i}: root mean square gap {r / top:.3%} of the height")
            for g, r, d in rival_gains(h, np.bincount(hx), best["human"], a, np.bincount(ax), best["ai"]):
                log.append(f"  mean change if a next best placement of {g} were the true one (gap {r / cur[g].density.max():.3%}): {d:.2f}")
            ways = joint(best["human"][0][1], best["ai"][0][1], hx, ax)
            log.append(f"  ways to put them on the dots: {len(ways)}")
            if not ways:
                raise SystemExit("\n".join(log + ["the two curves cannot be met on the visible dots"]))
            sdg = [np.std(np.repeat((a[ax] - h[hx]), 1 + np.array(w))) for w in ways]
            w = ways[int(np.argsort(sdg)[len(sdg) // 2])]; times = 1 + np.array(w)
            H, A = np.repeat(h[hx], times), np.repeat(a[ax], times)
            for j in (int(np.argmin(sdg)), int(np.argmax(sdg))):
                t = 1 + np.array(ways[j]); z = table1(np.repeat(h[hx], t), np.repeat(a[ax], t)).iloc[2]
                log.append(f"  interval of the change over these ways, extreme case: {z.low:.1f} to {z.high:.1f}")
            alloc = [(round(h[i], 2), round(a[j], 2), int(t)) for i, j, t in zip(hx, ax, times)]
        data[e] = (H, A)
        tabs.append(table1(H, A).assign(exam=e))
        tabs.append(table1(h[hx], a[ax], draws=5000).assign(exam=e + ", each dot once") if k else tabs.pop(-1))
    T = pd.concat(tabs, ignore_index=True)
    T = T.merge(pd.read_csv(printed, comment="#"), on=["exam", "row"], how="left")
    if alloc:
        pd.DataFrame(alloc, columns=["human", "assisted", "students"]).to_csv(os.path.join(figs, "students_per_dot.csv"), index=False)
    T.round(3).to_csv(os.path.join(out, "table1_from_figures.csv"), index=False)
    full = T[T.p_value.notna()]
    same = (full.value.round(1) - full.p_value).abs() < .051
    exact = (full.value.round(1) - full.p_value).abs() < .001
    ends = np.r_[full.low - full.p_low, full.high - full.p_high]
    log.append(f"Table 1: {int(exact.sum())} of {len(full)} values round to the printed one, {int(same.sum())} within one unit of the last digit")
    log.append(f"  interval ends: {int((abs(ends) <= .5).sum())} of {len(ends)} within 0.5, largest gap {abs(ends).max():.2f}")
    pr = pd.read_csv(printed, comment="#").set_index(["exam", "row"])
    for i, d in (("percentile", "pairs"), ("bca", "pairs"), ("percentile", "apart"), ("bca", "apart")):
        g = []
        for e, (H, A) in data.items():
            t = table1(H, A, interval=i, draw=d).set_index("row"); q = pr.loc[e].loc[t.index]
            g += [t.low - q.p_low, t.high - q.p_high]
        g = np.abs(np.concatenate(g))
        log.append(f"  other choices, interval={i}, draw={d}: {int((g <= .5).sum())} of {len(g)} ends within 0.5, average gap {g.mean():.2f}, largest {g.max():.2f}")
    m = T[(T.exam == "mc")].set_index("row").value
    for r, t in (("human mean", 59.1), ("assisted mean", 88.0), ("mean change", 28.9)):
        log.append(f"  multiple choice, {r}: {m[r]:.3f} against {t}: {'rounds' if round(m[r], 1) == t else 'does not round'}, {abs(m[r] / t - 1):.2%} apart")
    v = T[T.exam == "mc, each dot once"].set_index("row").value
    if len(v):
        log.append(f"  wrong variant, each visible dot one student: change {v['mean change']:.2f}, {abs(v['mean change'] / 28.9 - 1):.1%} from 28.9")
    open(os.path.join(out, "checks.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log)); print(full.round(2).to_string(index=False))


if __name__ == "__main__":
    main(*sys.argv[1:4])
