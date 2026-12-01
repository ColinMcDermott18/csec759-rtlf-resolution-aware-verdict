# 2026-11-06: full-size re-run of the leak files that v2 did not detect natively in the 50k-per-class batch.
# Selection rule (fixed by the 50k summary, no hand-picking): kind=l, level 0, v2 exit code != 11.
# Same files, ALL rows (no subsample), native resolution only, modes baseline and v2.
import argparse, csv, glob, os
ap = argparse.ArgumentParser()
ap.add_argument("--root", default="datasets/measurements_qualitative")
ap.add_argument("--summary", default="raw/a3_realsw/runs/summary_realsw_runs.csv")
ap.add_argument("--out", default="datasets/A3_cases")
ap.add_argument("--jobs", required=True)
ap.add_argument("--index", default="derived/a3_realsw_full_cases.csv")
ap.add_argument("--confs", default="baseline,v2")
ap.add_argument("--dry", action="store_true")
a = ap.parse_args()
LIBS = {"nss": "NSS-3.87", "gnutls": "GNUTLS-3.7.8", "botan": "BOTAN-2.19.3",
        "tlslite": "TLSLITE_NG-0.8.0-alpha43", "mbed": "MBEDTLS-3.3.0"}
ATTS = {"B": "Bleichenbacher", "P": "PaddingOracle", "L": "Lucky13"}
rows = list(csv.DictReader(open(a.summary)))
sel = sorted({(r["lib"], r["attack"], r["pair"]) for r in rows
              if r["kind"] == "l" and r["level"] == "0" and r["mode"] == "v2" and r["code"] != "11"})
confs = a.confs.split(",")
index, jobs = [], []
for lib, att, pair in sel:
    fs = sorted(glob.glob(os.path.join(a.root, LIBS[lib], ATTS[att], "*.csv")))
    f = fs[int(pair)]
    b, m = [], []
    with open(f, newline="") as fh:
        r = csv.reader(fh); next(r)
        for x in r:
            if x:
                (b if x[0].strip() == "BASELINE" else m).append(int(x[1]))
    name = f"rf_{lib}_{att}_p{int(pair):02d}_L0"
    print(f"{name}: {os.path.basename(f)}: {len(b)}/{len(m)} rows")
    index.append([name, lib, att, pair, os.path.basename(f), len(b), len(m)])
    jobs += [f"{name} {c} 1" for c in confs]
    if not a.dry:
        d = os.path.join(a.out, name); os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "data.csv"), "w") as fh:
            fh.write("V1,V2\n")
            for k, vs in (("BASELINE", b), ("MODIFIED", m)):
                fh.write("".join(f"{k},{v}\n" for v in vs))
print(f"{len(sel)} files, {len(jobs)} jobs" + (" (dry run, nothing written)" if a.dry else ""))
if not a.dry:
    os.makedirs(os.path.dirname(a.jobs) or ".", exist_ok=True)
    os.makedirs(os.path.dirname(a.index) or ".", exist_ok=True)
    with open(a.index, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["case", "lib", "attack", "pair", "source_file", "n_base", "n_mod"]); w.writerows(index)
    with open(a.jobs, "w") as fh:
        fh.write("\n".join(jobs) + "\n")
