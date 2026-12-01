# usage: python3 scripts/summarize_realsw_full.py FULL_OUT_ROOT [SUMMARY_50K_CSV]
# Compares the full-size (all rows) native runs with the 50k-per-class runs of the same files.
import csv, os, re, sys
from collections import Counter
root = sys.argv[1]
s50 = sys.argv[2] if len(sys.argv) > 2 else "raw/a3_realsw/runs/summary_realsw_runs.csv"
pat = re.compile(r"^rf_([a-z]+)_([BPL])_p([0-9]+)_L0$")
full, bad, el = {}, [], {}
for dp, _, fs in os.walk(root):
    if "run.meta" not in fs: continue
    p = dp.rstrip("/").split("/"); m = pat.match(p[-2])
    if not m: continue
    meta = {}
    for line in open(os.path.join(dp, "run.meta")):
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    mode = re.sub(r"_s[0-9]+$", "", p[-1]); rc = int(meta.get("result_code", -1))
    full[(m[1], m[2], m[3], mode)] = rc
    el[(m[1], m[2], m[3], mode)] = meta.get("elapsed_s", "")
    if rc not in (10, 11, 12): bad.append((p[-2], mode, rc))
old = {}
for r in csv.DictReader(open(s50)):
    if r["kind"] == "l" and r["level"] == "0":
        old[(r["lib"], r["attack"], r["pair"], r["mode"])] = int(r["code"])
files = sorted({k[:3] for k in full})
print(f"runs read: {len(full)} | files: {len(files)} | invalid: {len(bad)} {bad[:10]}")
print(f"\n{'file':<18} | 50k: base/v1/v2 | 500k: base/v2 | elapsed s (base, v2)")
for f in files:
    print(f"{'/'.join(f):<18} | {old.get(f+('baseline',))}/{old.get(f+('full',))}/{old.get(f+('v2',))}"
          f"{'':>8} | {full.get(f+('baseline',))}/{full.get(f+('v2',))}"
          f"{'':>10} | {el.get(f+('baseline',))}, {el.get(f+('v2',))}")
cells = sorted({f[:2] for f in files})
print("\nper cell: files, 500k baseline detects (11), v2 detects (11), v2 exit 12, baseline-v2 disagreements")
tb = tv = t12 = td = 0
for c in cells:
    fs = [f for f in files if f[:2] == c]
    b = sum(full.get(f+('baseline',)) == 11 for f in fs); v = sum(full.get(f+('v2',)) == 11 for f in fs)
    x = sum(full.get(f+('v2',)) == 12 for f in fs); d = sum(full.get(f+('baseline',)) != full.get(f+('v2',)) for f in fs)
    tb += b; tv += v; t12 += x; td += d
    print(f"  {c[0]}/{c[1]}: {len(fs)} files, {b}, {v}, {x}, {d}")
print(f"\ntotal: {len(files)} files; baseline detects {tb}; v2 detects {tv}; v2 exit 12 on {t12}; disagreements {td}")
