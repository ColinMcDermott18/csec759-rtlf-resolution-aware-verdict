# 2026-11-11: cost and size sweep cases. ONE real leak file, native resolution, several row counts per class.
# Jobs are ordered rep -> size -> mode so that drift is spread across modes. Run with PAR=1 on an idle machine.
import argparse, csv, glob, os, random
ap = argparse.ArgumentParser()
ap.add_argument("--root", default="datasets/measurements_qualitative")
ap.add_argument("--lib-dir", default="GNUTLS-3.7.8")
ap.add_argument("--att-dir", default="PaddingOracle")
ap.add_argument("--pair", type=int, default=2)
ap.add_argument("--tag", default="gnutls_P_p02")
ap.add_argument("--sizes", default="5000,15000,50000,150000")
ap.add_argument("--confs", default="baseline,v2")
ap.add_argument("--reps", type=int, default=3)
ap.add_argument("--seed", type=int, default=759)
ap.add_argument("--out", default="datasets/A3_cases")
ap.add_argument("--jobs", required=True)
ap.add_argument("--index", default="derived/a3_timing_cases.csv")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
fs = sorted(glob.glob(os.path.join(a.root, a.lib_dir, a.att_dir, "*.csv")))
f = fs[a.pair]
b, m = [], []
with open(f, newline="") as fh:
    r = csv.reader(fh); next(r)
    for x in r:
        if x:
            (b if x[0].strip() == "BASELINE" else m).append(int(x[1]))
sizes = [int(s) for s in a.sizes.split(",")]
confs = a.confs.split(",")
print(f"source: {os.path.basename(f)} ({len(b)}/{len(m)} rows per class)")
index, jobs = [], []
for n in sizes:
    if n > min(len(b), len(m)):
        raise SystemExit(f"size {n} exceeds available rows")
    name = f"rt_{a.tag}_n{n:06d}"
    sb = random.Random(f"{a.seed}-{f}-b").sample(b, n)
    sm = random.Random(f"{a.seed}-{f}-m").sample(m, n)
    index.append([name, os.path.basename(f), n])
    print(f"  {name}: {n} rows per class")
    if not a.dry:
        d = os.path.join(a.out, name); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "data.csv"), "w") as fh:
            fh.write("V1,V2\n")
            for k, vs in (("BASELINE", sb), ("MODIFIED", sm)):
                fh.write("".join(f"{k},{v}\n" for v in vs))
for rep in range(1, a.reps + 1):
    for n in sizes:
        for c in confs:
            jobs.append(f"rt_{a.tag}_n{n:06d} {c} {rep}")
print(f"{len(sizes)} sizes x {len(confs)} modes x {a.reps} reps = {len(jobs)} jobs" + (" (dry run, nothing written)" if a.dry else ""))
if not a.dry:
    os.makedirs(os.path.dirname(a.jobs) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(a.index) or ".", exist_ok=True)
    with open(a.index, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["case", "source_file", "rows_per_class"]); w.writerows(index)
    with open(a.jobs, "w") as fh:
        fh.write("\n".join(jobs) + "\n")
