# usage: python3 scripts/summarize_realsw.py OUT_ROOT
# Real-software family (2026-11-06). Case names: r{l|n}_{lib}_{att}_pNN_L{level}; run folder: {case}/{mode}_s{seed}
import csv, os, re, sys
from collections import Counter, defaultdict

root = sys.argv[1]
pat = re.compile(r"^r([ln])_([a-z]+)_([BPL])_p([0-9]+)_L([0-9]+)$")
code, elapsed, bad = {}, defaultdict(list), []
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
    rc = int(meta.get("result_code", -1))
    key = (m[1], m[2], m[3], m[4], int(m[5]), mode)   # kind, lib, att, pair, level, mode
    code[key] = rc
    if rc not in (10, 11, 12):
        bad.append((parts[-2], mode, rc))
    try: elapsed[mode].append(float(meta.get("elapsed_s", "nan")))
    except ValueError: pass

levels = sorted({k[4] for k in code}); modes = ("baseline", "full", "v2")
def files(kind):
    return sorted({(k[1], k[2], k[3]) for k in code if k[0] == kind})
def g(kind, f, L, md):
    return code.get((kind, f[0], f[1], f[2], L, md))
def tally(kind, fs, L, md):
    c = Counter(g(kind, f, L, md) for f in fs); return c

print(f"runs read: {len(code)} | leak files: {len(files('l'))} | null files: {len(files('n'))}")
print(f"invalid results (exit code not 10/11/12, kept in the counts as failures): {len(bad)}")
for b in bad[:20]: print("   ", b)

print("\n== NULL family (split-half, true nulls). exit 10 No Diff / 11 Diff / 12 Inconclusive")
nf = files("n")
print(f"{'level':>6} | " + " | ".join(f"{m:^16}" for m in modes))
for L in levels:
    row = f"{L:>6} | "
    cells = []
    for md in modes:
        c = tally("n", nf, L, md); cells.append(f"{c[10]:>4}/{c[11]}/{c[12]:<4} ({c[12]/max(1,len(nf)):.0%})")
    print(row + " | ".join(f"{x:^16}" for x in cells))
print("(each cell: 10/11/12 counts, then share of exit 12)")

print("\n== NULL: share of exit 12 by library x attack cell, v1 / v2, by level")
cells = sorted({(f[0], f[1]) for f in nf})
print(f"{'cell':<12}{'files':>6} | " + " | ".join(f"L{L:<5}v1  v2" for L in levels))
for lib, att in cells:
    fs = [f for f in nf if (f[0], f[1]) == (lib, att)]
    r = f"{lib+'/'+att:<12}{len(fs):>6} | "
    for L in levels:
        a = sum(g("n", f, L, "full") == 12 for f in fs); b = sum(g("n", f, L, "v2") == 12 for f in fs)
        r += f"{a}/{len(fs)} {b}/{len(fs)}".ljust(12) + "| "
    print(r)

print("\n== NULL: baseline false positives (exit 11) by level")
for L in levels:
    c = tally("n", nf, L, "baseline"); print(f"  level {L}: {c[11]} of {len(nf)}")

print("\n== LEAK family (cell-level labels from the paper's code review)")
lf = files("l")
lcells = sorted({(f[0], f[1]) for f in lf})
print(f"{'cell':<12}{'files':>6} | native: baseline 11 | v1 12 | v2 12 | v2 11 (of files)")
det = []
for lib, att in lcells:
    fs = [f for f in lf if (f[0], f[1]) == (lib, att)]
    b11 = [f for f in fs if g("l", f, 0, "baseline") == 11]; det += b11
    v1 = sum(g("l", f, 0, "full") == 12 for f in fs); v2 = sum(g("l", f, 0, "v2") == 12 for f in fs)
    v2d = sum(g("l", f, 0, "v2") == 11 for f in fs)
    print(f"{lib+'/'+att:<12}{len(fs):>6} | {len(b11):>19} | {v1:>6} | {v2:>6} | {v2d}")
print(f"\ncells: {len(lcells)}; cells with at least one natively detected file: "
      f"{sum(any(g('l', f, 0, 'baseline') == 11 for f in lf if (f[0], f[1]) == c) for c in lcells)}")

print("\n== LEAK: verdict counts per level (all leak files)")
print(f"{'level':>6} | " + " | ".join(f"{m:^16}" for m in modes))
for L in levels:
    cs = []
    for md in modes:
        c = tally("l", lf, L, md); cs.append(f"{c[10]:>4}/{c[11]}/{c[12]:<4}")
    print(f"{L:>6} | " + " | ".join(f"{x:^16}" for x in cs))

print("\n== SILENT MISSES: natively detected leak files the baseline stops detecting (exit 10)")
print(f"{'level':>6} {'det.files':>10} {'base 11':>8} {'misses':>7} | v2 on misses 10/11/12 | v1 on misses 10/11/12")
tot = v2c = v1c = 0
for L in levels:
    if L == 0: continue
    miss = [f for f in det if g("l", f, L, "baseline") == 10]
    c2 = tally("l", miss, L, "v2"); c1 = tally("l", miss, L, "full")
    tot += len(miss); v2c += c2[11] + c2[12]; v1c += c1[11] + c1[12]
    print(f"{L:>6} {len(det):>10} {sum(g('l', f, L, 'baseline') == 11 for f in det):>8} {len(miss):>7} | "
          f"{c2[10]:>6}/{c2[11]}/{c2[12]:<8} | {c1[10]:>6}/{c1[11]}/{c1[12]}")
print(f"\nsilent misses in total: {tot}" + (f"; v2 returns 11/12 on {v2c} ({v2c/tot:.0%}); v1 on {v1c} ({v1c/tot:.0%})" if tot else " (none: the real leaks are far above the tested levels)"))
b11 = [(f, L) for f in det for L in levels if g("l", f, L, "baseline") == 11]
ag = sum(g("l", f, L, "v2") == 11 for f, L in b11)
print(f"where the baseline returns 11 (detected files, all levels): v2 returns 11 in {ag} of {len(b11)}")
print("\nfiles NOT detected natively (leak files, baseline 10 or 12 at level 0):")
for f in lf:
    if f not in det:
        print("   ", f, "native codes b/v1/v2:", g("l", f, 0, "baseline"), g("l", f, 0, "full"), g("l", f, 0, "v2"),
              "| v2 at", ",".join(f"L{L}:{g('l', f, L, 'v2')}" for L in levels if L))

print("\n== mean elapsed_s per mode (loaded machine, NOT a clean cost measurement)")
for md in modes:
    e = [x for x in elapsed[md] if x == x]
    if e: print(f"  {md}: {sum(e)/len(e):.0f} s over {len(e)} runs")

out = os.path.join(root, "summary_realsw_runs.csv")
with open(out, "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["kind", "lib", "attack", "pair", "level", "mode", "code"])
    for k, v in sorted(code.items()): w.writerow(list(k) + [v])
print("\nwrote", out)
