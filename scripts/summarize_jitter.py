# usage: python3 scripts/summarize_jitter.py OUT_ROOT   (default raw/a3_jitter/runs)
# Tallies exit codes by kind, level and mode; for leaks also the floored (non-jittered) counts from
# raw/a3_heldout/leak/summary_leak_runs.csv for comparison.
import csv, os, re, sys
from collections import Counter, defaultdict
root = sys.argv[1] if len(sys.argv) > 1 else "raw/a3_jitter/runs"
pre = sys.argv[2] if len(sys.argv) > 2 else "jit_"
pat = re.compile(r"^" + re.escape(pre) + r"(lk|nul)_(.+)_(it[0-9]+)_L([0-9]+)$")
res = {}
for c in sorted(os.listdir(root)):
    m = pat.match(c)
    if not m: continue
    for mode in ("baseline", "v2"):
        p = os.path.join(root, c, f"{mode}_s1", "run.meta")
        code = "MISSING"
        if os.path.isfile(p):
            for ln in open(p):
                if ln.startswith("result_code:"): code = ln.split(":")[1].strip()
        res[(m[1], m[2], m[3], int(m[4]), mode)] = code
tally = defaultdict(Counter)
for (kind, ch, it, L, mode), code in res.items(): tally[(kind, L, mode)][code] += 1
lines = ["JITTERED cases (uniform [0,L) added to floored data). Codes: 10 No Diff, 11 Diff, 12 Inconclusive"]
for kind, lab in (("nul", "NULLS (11 = false positive, 12 = false Inconclusive)"), ("lk", "LEAKS (10 = silent miss)")):
    lines.append(f"\n== {lab}")
    lines.append(f"{'level':>6} {'mode':>9} | {'n':>3} {'10':>4} {'11':>4} {'12':>4} {'MISS':>5}")
    for L in sorted({k[1] for k in tally if k[0] == kind}):
        for mode in ("baseline", "v2"):
            t = tally[(kind, L, mode)]
            lines.append(f"{L:>6} {mode:>9} | {sum(t.values()):>3} {t['10']:>4} {t['11']:>4} {t['12']:>4} {t['MISSING']:>5}")
flo = {}
fp = "raw/a3_heldout/leak/summary_leak_runs.csv"
if os.path.isfile(fp):
    for r in csv.DictReader(open(fp)): flo[(r["channel"], r["file"], int(r["level"]), r["mode"])] = r["code"]
    lines.append("\n== LEAKS, same files, FLOORED but not jittered (from summary_leak_runs.csv)")
    lines.append(f"{'level':>6} {'mode':>9} | {'n':>3} {'10':>4} {'11':>4} {'12':>4}")
    for L in sorted({k[3] for k in res if k[0] == "lk"}):
        for mode in ("baseline", "v2"):
            t = Counter(flo.get((k[1], k[2], L, mode), "NA") for k in res if k[0] == "lk" and k[3] == L and k[4] == "baseline")
            lines.append(f"{L:>6} {mode:>9} | {sum(t.values()):>3} {t['10']:>4} {t['11']:>4} {t['12']:>4}")
lines.append("\n== per leak file at each level (baseline/v2 jittered | baseline/v2 floored)")
for (kind, ch, it, L, mode) in sorted(res):
    if kind == "lk" and mode == "baseline":
        lines.append(f"  {ch:<22} {it:<7} L{L:<5} {res[(kind,ch,it,L,'baseline')]}/{res[(kind,ch,it,L,'v2')]} | {flo.get((ch,it,L,'baseline'),'NA')}/{flo.get((ch,it,L,'v2'),'NA')}")
out = "\n".join(lines); print(out)
open(os.path.join(os.path.dirname(root.rstrip('/')), "summary_jitter.txt"), "w").write(out + "\n")
