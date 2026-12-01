# usage: python3 scripts/summarize_a3_batch.py OUT_ROOT
import csv, os, re, sys
from collections import Counter

root = sys.argv[1]
pat = re.compile(r"^([a-z]+)_(.+)_(it[0-9]+)_L([0-9]+)$")
rows = []
for dirpath, _, files in os.walk(root):
    if "run.meta" not in files:
        continue
    parts = dirpath.rstrip("/").split("/")
    case, run = parts[-2], parts[-1]
    m = pat.match(case)
    if not m:
        continue
    meta = {}
    for line in open(os.path.join(dirpath, "run.meta")):
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    rows.append(dict(case=case, prefix=m[1], channel=m[2], file=m[3], level=int(m[4]),
                     mode=re.sub(r"_s[0-9]+$", "", run),
                     code=int(meta.get("result_code", -1)),
                     elapsed_s=float(meta.get("elapsed_s", "nan"))))
levels = sorted({r["level"] for r in rows})
channels = sorted({r["channel"] for r in rows})
modes = [m for m in ("baseline", "full", "v2") if any(r["mode"] == m for r in rows)]
print(f"runs read: {len(rows)} | distinct files: {len({(r['channel'], r['file']) for r in rows})}\n")

print("== exit codes by level and mode (10 = No Diff, 11 = Diff, 12 = Inconclusive)")
print(f"{'level':>6} {'mode':>9} {'10':>5} {'11':>5} {'12':>5} {'other':>6}")
for L in levels:
    for md in modes:
        c = Counter(r["code"] for r in rows if r["level"] == L and r["mode"] == md)
        other = sum(v for k, v in c.items() if k not in (10, 11, 12))
        print(f"{L:>6} {md:>9} {c[10]:>5} {c[11]:>5} {c[12]:>5} {other:>6}")

def share12(md):
    print(f"\n== share of exit 12 by channel x level, mode {md}")
    print(f"{'channel':<22}" + "".join(f"{L:>7}" for L in levels))
    for ch in channels:
        line = f"{ch:<22}"
        for L in levels:
            xs = [r["code"] for r in rows if r["channel"] == ch and r["level"] == L and r["mode"] == md]
            line += f"{(sum(x == 12 for x in xs) / len(xs)) if xs else float('nan'):>7.2f}"
        print(line)
for md in ("full", "v2"):
    if md in modes:
        share12(md)

print("\n== baseline Diff (exit 11) per level, i.e. false positives on null data")
for L in levels:
    xs = [r["code"] for r in rows if r["level"] == L and r["mode"] == "baseline"]
    print(f"  level {L}: {sum(x == 11 for x in xs)} of {len(xs)}")

print("\n== mean elapsed seconds by mode (NOT a clean cost measurement)")
for md in modes:
    xs = [r["elapsed_s"] for r in rows if r["mode"] == md]
    print(f"  {md}: {sum(xs) / len(xs):.1f}")

out = os.path.join(root, "summary_runs.csv")
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
    w.writeheader(); w.writerows(rows)
print("\nwrote", out)
