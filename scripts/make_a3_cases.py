# post-A3 (2026-11-03): builds coarsened case folders from ground-truth files.
import argparse, csv, os, random, statistics

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)         # one condition folder of source CSVs
ap.add_argument("--prefix", required=True)      # case-name prefix, e.g. nul
ap.add_argument("--n-files", type=int, required=True)
ap.add_argument("--levels", default="0,16,64,256,1024")   # floor step in cycles; 0 = native
ap.add_argument("--rows-per-class", type=int, default=0)  # 0 = keep all rows
ap.add_argument("--seed", type=int, default=759)
ap.add_argument("--out", default="datasets/A3_cases")
ap.add_argument("--jobs", required=True)
ap.add_argument("--index", default="derived/a3_post_cases.csv")
ap.add_argument("--confs", default="baseline,full,v2")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

def read(path):
    with open(path, newline="") as fh:
        r = csv.reader(fh)
        next(r)
        return [(x[0].strip(), int(x[1])) for x in r if x]

files = sorted(f for f in os.listdir(a.src) if f.endswith(".csv"))
picked = sorted(random.Random(a.seed).sample(files, a.n_files))
levels = [int(x) for x in a.levels.split(",")]
confs = a.confs.split(",")
cond = (os.path.basename(a.src.rstrip("/")).replace("measurements-", "")
        .replace("%", "pct").replace(".", "p"))
index, jobs = [], []
for f in picked:
    rows = read(os.path.join(a.src, f))
    b = [v for k, v in rows if k == "BASELINE"]
    m = [v for k, v in rows if k == "MODIFIED"]
    if a.rows_per_class:
        b, m = b[:a.rows_per_class], m[:a.rows_per_class]
    print(f"{f}: n/class {len(b)}/{len(m)}, median BASELINE - MODIFIED = "
          f"{statistics.median(b) - statistics.median(m)}")
    tag = f[:-4].split("-")[-1]
    for L in levels:
        name = f"{a.prefix}_{cond}_{tag}_L{L}"
        index.append([name, cond, f, L, len(b)])
        jobs += [f"{name} {c} 1" for c in confs]
        if a.dry:
            continue
        d = os.path.join(a.out, name)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "data.csv"), "w") as fh:
            fh.write("V1,V2\n")
            for k, vs in (("BASELINE", b), ("MODIFIED", m)):
                for v in vs:
                    fh.write(f"{k},{(v // L) * L if L else v}\n")
print(f"{cond}: {len(picked)} files x {len(levels)} levels = {len(index)} cases, {len(jobs)} jobs"
      + (" (dry run, nothing written)" if a.dry else ""))
if not a.dry:
    os.makedirs(os.path.dirname(a.jobs) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(a.index) or ".", exist_ok=True)
    new = not os.path.exists(a.index)
    with open(a.index, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["case", "condition", "source_file", "level_cycles", "rows_per_class"])
        w.writerows(index)
    with open(a.jobs, "a") as fh:
        fh.write("\n".join(jobs) + "\n")
