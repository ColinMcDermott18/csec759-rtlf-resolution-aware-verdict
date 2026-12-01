# Usage: python3 -I scripts/make_null_case.py <in.csv> <out.csv> <seed>
# Keeps only BASELINE rows, shuffles them, labels half BASELINE and half MODIFIED.
import sys, csv, random
src, dst, seed = sys.argv[1], sys.argv[2], int(sys.argv[3])
rows = []
with open(src) as fh:
    r = csv.reader(fh); next(r)
    for lab, v in r:
        if lab.strip() == "BASELINE": rows.append(v.strip())
random.Random(seed).shuffle(rows)
h = len(rows) // 2
with open(dst, "w") as out:
    out.write("V1,V2\n")
    for v in rows[:h]: out.write(f"BASELINE,{v}\n")
    for v in rows[h:2*h]: out.write(f"MODIFIED,{v}\n")
print("null case rows:", 2*h, "per class:", h)
