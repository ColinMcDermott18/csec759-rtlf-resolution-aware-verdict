# Usage: python3 -I scripts/native_resolution_scan.py <csv files...>
# Same quantities as resolution_check.R: pooled uvf, whole-number test, GCD of gaps (R).
import sys, csv, math
print("file,rows,distinct,uvf,all_integer,R")
for p in sys.argv[1:]:
    vals = []
    with open(p) as fh:
        r = csv.reader(fh); next(r)
        for row in r: vals.append(float(row[1]))
    u = sorted(set(vals))
    integer = all(v == int(v) for v in u)
    g = 0
    if integer:
        for a, b in zip(u, u[1:]):
            g = math.gcd(g, int(b - a))
            if g == 1: break
    print(f'"{p}",{len(vals)},{len(u)},{len(u)/len(vals):.4f},{integer},{g}')
