# 2026-11-13: Welch t-test (two-sided, alpha 0.009 as in the RTLF paper) on every case folder's data.csv.
# usage: python3 scripts/ttest_cases.py [--cases datasets/A3_cases] [--alpha 0.009] [--out derived/ttest_results.csv]
# Then prints tallies by family and level; for real-software and artificial-leak cases it sets the t-test next to the
# stored baseline RTLF and v2 verdicts (exit 11 = Diff) from the summary CSVs. Read-only on the case and summary files.
import argparse, csv, math, os, re
from collections import defaultdict
import numpy as np
ap = argparse.ArgumentParser()
ap.add_argument("--cases", default="datasets/A3_cases")
ap.add_argument("--alpha", type=float, default=0.009)
ap.add_argument("--out", default="derived/ttest_results.csv")
ap.add_argument("--real-summary", default="raw/a3_realsw/runs/summary_realsw_runs.csv")
ap.add_argument("--leak-summary", default="raw/a3_heldout/leak/summary_leak_runs.csv")
a = ap.parse_args()
try:
    from scipy import stats
    def pval(t, df): return float(2 * stats.t.sf(abs(t), df))
    PMODE = "scipy t distribution"
except ImportError:
    def pval(t, df): return math.erfc(abs(t) / math.sqrt(2))      # normal approximation, fine for df > 1000
    PMODE = "normal approximation (scipy missing; valid because df is in the thousands)"
pat_real = re.compile(r"^r([ln])_([a-z]+)_([BPL])_p([0-9]+)_L([0-9]+)$")
pat_art = re.compile(r"^(lk|nul)_(.+)_(it[0-9]+)_L([0-9]+)$")
rows = []
for case in sorted(os.listdir(a.cases)):
    p = os.path.join(a.cases, case, "data.csv")
    if not os.path.isfile(p) or not (pat_real.match(case) or pat_art.match(case)):
        continue
    b, m = [], []
    with open(p) as fh:
        next(fh)
        for line in fh:
            k, v = line.rstrip("\n").split(",")
            (b if k.strip() == "BASELINE" else m).append(float(v))
    b, m = np.array(b), np.array(m)
    vb, vm = b.var(ddof=1) / len(b), m.var(ddof=1) / len(m)
    if vb + vm == 0:
        t, df, pv = 0.0, float("inf"), 1.0
    else:
        t = (b.mean() - m.mean()) / math.sqrt(vb + vm)
        df = (vb + vm) ** 2 / (vb ** 2 / (len(b) - 1) + vm ** 2 / (len(m) - 1))
        pv = pval(t, df)
    rows.append([case, len(b), len(m), b.mean() - m.mean(), t, df, pv, 11 if pv < a.alpha else 10])
os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
with open(a.out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["case", "n_base", "n_mod", "mean_diff", "t", "df", "p", "code"]); w.writerows(rows)
print(f"cases read: {len(rows)} | alpha {a.alpha} | p-values: {PMODE}\nwrote {a.out}")
code = {r[0]: r[7] for r in rows}

def loadcsv(path):
    return list(csv.DictReader(open(path))) if os.path.isfile(path) else []

# ---- real software
real = {}
for r in loadcsv(a.real_summary):
    real[(r["kind"], r["lib"], r["attack"], r["pair"], int(r["level"]), r["mode"])] = int(r["code"])
if real:
    levels = sorted({k[4] for k in real})
    for kind, label in (("n", "REAL nulls (split-half): false positives, exit 11"), ("l", "REAL leaks: detections, exit 11")):
        print(f"\n== {label}")
        print(f"{'level':>6} {'files':>6} | {'t-test':>7} {'baseline':>9} {'v2':>4} | t only / baseline only")
        for L in levels:
            fs = sorted({k[:4] for k in real if k[0] == kind and k[4] == L})
            tt = {f: code.get(f"r{kind}_{f[1]}_{f[2]}_p{int(f[3]):02d}_L{L}") for f in fs}
            bl = {f: real.get(f + (L, "baseline")) for f in fs}; v2 = {f: real.get(f + (L, "v2")) for f in fs}
            nt = sum(tt[f] == 11 for f in fs); nb = sum(bl[f] == 11 for f in fs); nv = sum(v2[f] == 11 for f in fs)
            to = sum(tt[f] == 11 and bl[f] != 11 for f in fs); bo = sum(bl[f] == 11 and tt[f] != 11 for f in fs)
            print(f"{L:>6} {len(fs):>6} | {nt:>7} {nb:>9} {nv:>4} | {to} / {bo}")
# ---- artificial families
art = defaultdict(dict)
for case, c in code.items():
    m = pat_art.match(case)
    if m: art[m[1]][(m[2], m[3], int(m[4]))] = c
for fam, label in (("nul", "ARTIFICIAL nulls: t-test false positives (exit 11)"), ("lk", "ARTIFICIAL leaks: detections (exit 11)")):
    d = art.get(fam, {})
    if not d: continue
    levels = sorted({k[2] for k in d})
    print(f"\n== {label}")
    leak_base = {}
    if fam == "lk":
        for r in loadcsv(a.leak_summary):
            leak_base[(r["channel"], r["file"], int(r["level"]), r["mode"])] = int(r["code"])
    hdr = f"{'level':>6} {'files':>6} | {'t-test':>7}" + (f" {'baseline':>9} {'v2':>4}" if leak_base else "")
    print(hdr)
    for L in levels:
        ks = [k for k in d if k[2] == L]
        nt = sum(d[k] == 11 for k in ks)
        line = f"{L:>6} {len(ks):>6} | {nt:>7}"
        if leak_base:
            nb = sum(leak_base.get((k[0], k[1], L, "baseline")) == 11 for k in ks)
            nv = sum(leak_base.get((k[0], k[1], L, "v2")) == 11 for k in ks)
            line += f" {nb:>9} {nv:>4}"
        print(line)
    if fam == "lk":
        print("\n   per channel (t-test / baseline / v2 detections out of files), levels 0 and 1024:")
        chans = sorted({k[0] for k in d})
        for ch in chans:
            out = []
            for L in (0, 1024):
                ks = [k for k in d if k[0] == ch and k[2] == L]
                if not ks: continue
                nt = sum(d[k] == 11 for k in ks)
                nb = sum(leak_base.get((k[0], k[1], L, "baseline")) == 11 for k in ks)
                nv = sum(leak_base.get((k[0], k[1], L, "v2")) == 11 for k in ks)
                out.append(f"L{L}: {nt}/{nb}/{nv} of {len(ks)}")
            print(f"   {ch:<28} " + " | ".join(out))
