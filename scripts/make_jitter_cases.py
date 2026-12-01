# 2026-11-13: jitter test. Takes the FLOORED artificial leak (lk_*) and null (nul_*) cases at the chosen levels and adds
# uniform integer jitter in [0, L) to every value, so the gcd resolution R collapses to 1 while the data stay coarse.
# New cases are named jit_<original case>. Jobs: "<case> <mode> 1" for baseline and v2, seed 1 (same as earlier runs).
# usage: python3 scripts/make_jitter_cases.py [--levels 256,1024] [--dry]
import argparse, csv, os, random, re
ap = argparse.ArgumentParser()
ap.add_argument("--cases", default="datasets/A3_cases")
ap.add_argument("--levels", default="256,1024")
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--jobs", default="raw/a3_jitter/jobs_jitter.txt")
ap.add_argument("--index", default="derived/a3_jitter_cases.csv")
ap.add_argument("--dry", action="store_true")
ap.add_argument("--div", type=int, default=1)      # jitter width = max(1, L // div)
ap.add_argument("--prefix", default="jit_")
a = ap.parse_args()
levels = {int(x) for x in a.levels.split(",")}
pat = re.compile(r"^(lk|nul)_(.+)_(it[0-9]+)_L([0-9]+)$")
src = []
for c in sorted(os.listdir(a.cases)):
    m = pat.match(c)
    if m and int(m[4]) in levels and os.path.isfile(os.path.join(a.cases, c, "data.csv")):
        src.append((c, m[1], int(m[4])))
jobs, index = [], []
for c, kind, L in src:
    rng = random.Random(f"{a.seed}-{c}")
    lines = open(os.path.join(a.cases, c, "data.csv")).read().splitlines()
    n = len(lines) - 1
    new = a.prefix + c
    index.append([new, c, kind, L, n])
    if not a.dry:
        d = os.path.join(a.cases, new); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "data.csv"), "w") as fh:
            fh.write(lines[0] + "\n")
            for ln in lines[1:]:
                k, v = ln.split(",")
                x = float(v) + rng.randrange(max(1, L // a.div))
                fh.write(f"{k},{int(x) if x == int(x) else x}\n")
    for mode in ("baseline", "v2"):
        jobs.append(f"{new} {mode} 1")
nl = sum(1 for r in index if r[2] == "lk"); nn = sum(1 for r in index if r[2] == "nul")
print(f"{nl} leak + {nn} null cases at levels {sorted(levels)} = {len(index)} cases, {len(jobs)} jobs; rows per class (first case): {index[0][4] // 2 if index else 0}"
      + (" (dry run, nothing written)" if a.dry else ""))
if not a.dry:
    os.makedirs(os.path.dirname(a.jobs), exist_ok=True); os.makedirs(os.path.dirname(a.index), exist_ok=True)
    open(a.jobs, "w").write("\n".join(jobs) + "\n")
    with open(a.index, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["case", "source", "kind", "level", "total_rows"]); w.writerows(index)
