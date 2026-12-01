# usage: python3 scripts/summarize_timing.py OUT_ROOT
import os, re, sys, statistics
from collections import defaultdict
root = sys.argv[1]
pat = re.compile(r"^rt_(.+)_n([0-9]+)$")
el, rc = defaultdict(list), defaultdict(list)
for dp, _, fs in os.walk(root):
    if "run.meta" not in fs: continue
    p = dp.rstrip("/").split("/"); m = pat.match(p[-2])
    if not m: continue
    meta = {}
    for line in open(os.path.join(dp, "run.meta")):
        if ":" in line:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip()
    mode = re.sub(r"_s[0-9]+$", "", p[-1]); n = int(m[2])
    try: el[(n, mode)].append(float(meta["elapsed_s"]))
    except (KeyError, ValueError): pass
    rc[(n, mode)].append(int(meta.get("result_code", -1)))
sizes = sorted({k[0] for k in el}); modes = sorted({k[1] for k in el})
print(f"runs read: {sum(len(v) for v in el.values())}; invalid exit codes: {sum(c not in (10, 11, 12) for v in rc.values() for c in v)}")
print(f"\n{'rows/class':>10} {'mode':<9}{'reps':>5}{'mean s':>9}{'min s':>9}{'max s':>9}{'sd s':>8}  exit codes")
for n in sizes:
    for md in modes:
        v = el.get((n, md), [])
        if not v: continue
        sd = statistics.stdev(v) if len(v) > 1 else 0.0
        print(f"{n:>10} {md:<9}{len(v):>5}{statistics.mean(v):>9.1f}{min(v):>9.1f}{max(v):>9.1f}{sd:>8.1f}  {sorted(set(rc[(n, md)]))}")
if "baseline" in modes and "v2" in modes:
    print("\nv2 versus baseline (ratio of mean elapsed):")
    for n in sizes:
        b, v = el.get((n, "baseline")), el.get((n, "v2"))
        if b and v: print(f"  {n:>7}: {statistics.mean(v)/statistics.mean(b):.4f}  ({(statistics.mean(v)/statistics.mean(b)-1)*100:+.2f}%)")
print("\nleast-squares fit of mean elapsed vs rows per class:")
for md in modes:
    xs = [n for n in sizes if el.get((n, md))]
    ys = [statistics.mean(el[(n, md)]) for n in xs]
    if len(xs) < 2: continue
    mx, my = statistics.mean(xs), statistics.mean(ys)
    sxx = sum((x-mx)**2 for x in xs); sxy = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    slope = sxy/sxx; icpt = my - slope*mx
    ss_tot = sum((y-my)**2 for y in ys); ss_res = sum((y-(icpt+slope*x))**2 for x, y in zip(xs, ys))
    print(f"  {md}: slope {slope*1000:.3f} s per 1000 rows/class, intercept {icpt:.1f} s, R^2 {1-ss_res/ss_tot:.5f}")
    if xs[0] > 0: print(f"      fixed overhead share at {xs[0]} rows: {icpt/ys[0]*100:.1f}%")
