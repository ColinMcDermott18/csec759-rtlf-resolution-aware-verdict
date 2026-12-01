# usage: python3 scripts/summarize_leak.py OUT_ROOT
import csv, os, re, sys
from collections import Counter, defaultdict

root = sys.argv[1]
pat = re.compile(r"^([a-z]+)_(.+)_(it[0-9]+)_L([0-9]+)$")
code = {}   # (channel, file, level, mode) -> exit code
for dirpath, _, files in os.walk(root):
    if "run.meta" not in files:
        continue
    parts = dirpath.rstrip("/").split("/")
    m = pat.match(parts[-2])
    if not m:
        continue
    meta = {}
    for line in open(os.path.join(dirpath, "run.meta")):
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    mode = re.sub(r"_s[0-9]+$", "", parts[-1])
    code[(m[2], m[3], int(m[4]), mode)] = int(meta.get("result_code", -1))

chans = sorted({k[0] for k in code}); levels = sorted({k[2] for k in code})
files = sorted({(k[0], k[1]) for k in code})
coarse = [L for L in levels if L > 0]
g = lambda ch, f, L, md: code.get((ch, f, L, md))
print(f"runs read: {len(code)} | files: {len(files)} | channels: {len(chans)}\n")

print("== NATIVE verdicts per channel (exit codes: 10 No Diff, 11 Diff, 12 Inconclusive)")
print(f"{'channel':<24}{'files':>6} | baseline 10/11/12 | v1 10/11/12 | v2 10/11/12")
for ch in chans:
    fs = [f for c, f in files if c == ch]
    row = f"{ch:<24}{len(fs):>6} |"
    for md in ("baseline", "full", "v2"):
        c = Counter(g(ch, f, 0, md) for f in fs)
        row += f" {c[10]:>4}/{c[11]}/{c[12]} |"
    print(row)

det = [(c, f) for c, f in files if g(c, f, 0, "baseline") == 11]
print(f"\nfiles detected natively by the baseline (exit 11): {len(det)} of {len(files)}")

print("\n== SILENT MISSES on natively detected files, by level")
print(f"{'level':>6} {'det.files':>10} {'base 11':>8} {'base 10':>8} | v2 on misses 10/11/12 | v1 on misses 10/11/12")
tot_miss = 0; v2_caught = 0; v1_caught = 0
for L in coarse:
    b11 = sum(g(c, f, L, "baseline") == 11 for c, f in det)
    miss = [(c, f) for c, f in det if g(c, f, L, "baseline") == 10]
    cv2 = Counter(g(c, f, L, "v2") for c, f in miss); cv1 = Counter(g(c, f, L, "full") for c, f in miss)
    tot_miss += len(miss); v2_caught += cv2[11] + cv2[12]; v1_caught += cv1[11] + cv1[12]
    print(f"{L:>6} {len(det):>10} {b11:>8} {len(miss):>8} | {cv2[10]:>6}/{cv2[11]}/{cv2[12]:<8} | {cv1[10]:>6}/{cv1[11]}/{cv1[12]}")
if tot_miss:
    print(f"\nsilent misses in total: {tot_miss}; v2 returns 11 or 12 on {v2_caught} ({v2_caught/tot_miss:.0%}); v1 on {v1_caught} ({v1_caught/tot_miss:.0%})")
else:
    print("\nno silent misses (baseline never dropped a natively detected file)")

b11_runs = [(c, f, L) for c, f in det for L in levels if g(c, f, L, "baseline") == 11]
agree = sum(g(c, f, L, "v2") == 11 for c, f, L in b11_runs)
print(f"\nwhere the baseline returns 11 (natively detected files, all levels): v2 returns 11 in {agree} of {len(b11_runs)}"
      + (f" ({agree/len(b11_runs):.0%})" if b11_runs else ""))

print("\n== same-mean, levels 64 and 256: baseline / v2 exit codes per file")
for c, f in files:
    if "same-mean" in c:
        print(f"  {c} {f}: " + "  ".join(f"L{L}: {g(c, f, L, 'baseline')}/{g(c, f, L, 'v2')}" for L in (64, 256)))

print("\n== files NOT detected natively: what v1 / v2 say at each level (exit-12 counts)")
und = [(c, f) for c, f in files if (c, f) not in det]
for L in levels:
    n1 = sum(g(c, f, L, "full") == 12 for c, f in und); n2 = sum(g(c, f, L, "v2") == 12 for c, f in und)
    print(f"  level {L}: v1 12 on {n1} of {len(und)}, v2 12 on {n2} of {len(und)}")

out = os.path.join(root, "summary_leak_runs.csv")
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["channel", "file", "level", "mode", "code"])
    for (c, f, L, md), v in sorted(code.items()): w.writerow([c, f, L, md, v])
print("\nwrote", out)
