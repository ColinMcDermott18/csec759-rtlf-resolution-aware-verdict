# 2026-11-06: real-software family. Leak cells = library x attack cells the paper's code review
# marks as leaking (cell-level labels only). Null files = split-half of ONE class of a file
# (a true null by construction, real software, real timer). Row subsample is random (seeded).
import argparse, csv, os, random, statistics, glob

ap = argparse.ArgumentParser()
ap.add_argument("--root", default="datasets/measurements_qualitative")
ap.add_argument("--levels", default="0,16,64,256,1024")
ap.add_argument("--rows-per-class", type=int, default=50000)
ap.add_argument("--null-files-per-cell", type=int, default=2)
ap.add_argument("--seed", type=int, default=759)
ap.add_argument("--out", default="datasets/A3_cases")
ap.add_argument("--jobs", required=True)
ap.add_argument("--index", default="derived/a3_realsw_cases.csv")
ap.add_argument("--confs", default="baseline,full,v2")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()

LIBS = {"nss": "NSS-3.87", "gnutls": "GNUTLS-3.7.8", "botan": "BOTAN-2.19.3",
        "tlslite": "TLSLITE_NG-0.8.0-alpha43", "mbed": "MBEDTLS-3.3.0"}
ATTS = {"B": "Bleichenbacher", "P": "PaddingOracle", "L": "Lucky13"}
# paper Section 7 code-review findings (cell level)
LEAK_CELLS = [("nss", "B"), ("tlslite", "B"), ("tlslite", "P"), ("gnutls", "P"), ("botan", "L")]
levels = [int(x) for x in a.levels.split(",")]
confs = a.confs.split(",")

def read(path):
    b, m = [], []
    with open(path, newline="") as fh:
        r = csv.reader(fh); next(r)
        for x in r:
            if x:
                (b if x[0].strip() == "BASELINE" else m).append(int(x[1]))
    return b, m

def files_of(lib, att):
    return sorted(glob.glob(os.path.join(a.root, LIBS[lib], ATTS[att], "*.csv")))

cases = []   # (name, kind, lib, att, src_file, b, m)
n = a.rows_per_class
for lib, att in LEAK_CELLS:
    for i, f in enumerate(files_of(lib, att)):
        b, m = read(f)
        rb = random.Random(f"{a.seed}-{f}-b")
        rm = random.Random(f"{a.seed}-{f}-m")
        b = rb.sample(b, n); m = rm.sample(m, n)
        cases.append((f"rl_{lib}_{att}_p{i:02d}", "leak", lib, att, os.path.basename(f), b, m))
for lib in LIBS:
    for att in ATTS:
        fs = files_of(lib, att)
        pick = sorted(random.Random(f"{a.seed}-null-{lib}-{att}").sample(fs, min(a.null_files_per_cell, len(fs))))
        for f in pick:
            b, _ = read(f)
            s = random.Random(f"{a.seed}-split-{f}").sample(b, 2 * n)
            cases.append((f"rn_{lib}_{att}_p{fs.index(f):02d}", "null", lib, att,
                          os.path.basename(f), s[:n], s[n:]))

index, jobs = [], []
for name0, kind, lib, att, src, b, m in cases:
    if kind == "leak":
        print(f"{name0}: {src}: median BASELINE - MODIFIED = {statistics.median(b) - statistics.median(m)}")
    for L in levels:
        name = f"{name0}_L{L}"
        index.append([name, kind, lib, att, src, L, len(b), len(m)])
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
nl = sum(1 for c in cases if c[1] == "leak"); nn = len(cases) - nl
print(f"{nl} leak files + {nn} null files = {len(cases)} files x {len(levels)} levels = {len(index)} cases, {len(jobs)} jobs"
      + (" (dry run, nothing written)" if a.dry else ""))
if not a.dry:
    os.makedirs(os.path.dirname(a.jobs) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(a.index) or ".", exist_ok=True)
    new = not os.path.exists(a.index)
    with open(a.index, "a", newline="") as fh:
        w = csv.writer(fh)
        if new:
            w.writerow(["case", "kind", "lib", "attack", "source_file", "level_ticks", "n_base", "n_mod"])
        w.writerows(index)
    with open(a.jobs, "a") as fh:
        fh.write("\n".join(jobs) + "\n")
