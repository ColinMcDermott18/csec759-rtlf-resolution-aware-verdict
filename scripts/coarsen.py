#!/usr/bin/env python3
"""
Coarsen a two-column RTLF-format timing CSV (V1=class label, V2=timing in ns)
to simulate a lower-resolution clock, for A2 discrete-data experiment.

Usage:
    python3 coarsen.py INPUT.csv OUTPUT.csv --bin-width 100000 [--seed 42] [--no-dither]
"""
import argparse
import numpy as np
import pandas as pd

def coarsen(infile, outfile, bin_width_ns, dither=True, seed=None):
    df = pd.read_csv(infile)
    df.columns = [c.strip() for c in df.columns]

    label_col, timing_col = df.columns[0], df.columns[1]
    df[label_col] = df[label_col].astype(str).str.strip()

    vals = df[timing_col].astype(float)

    rng = np.random.default_rng(seed)
    if dither:
        # dither before flooring so repeated bin-edge alignment isn't an artifact
        vals = vals + rng.uniform(0.0, bin_width_ns, size=len(vals))

    coarsened = np.floor(vals / bin_width_ns).astype(np.int64) * bin_width_ns
    df[timing_col] = coarsened

    df.to_csv(outfile, index=False)

    print(f"[coarsen] {infile} -> {outfile}")
    print(f"  bin_width_ns={bin_width_ns} dither={dither} seed={seed}")
    print(f"  rows={len(df)}, unique_bins={df[timing_col].nunique()}")

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("infile")
    p.add_argument("outfile")
    p.add_argument("--bin-width", type=int, required=True,
                    help="Bin width in nanoseconds (e.g. 100000 for 100us)")
    p.add_argument("--seed", type=int, default=None,
                    help="RNG seed for dither (omit for random)")
    p.add_argument("--no-dither", action="store_true",
                    help="Disable dithering (floor-only; not recommended as primary evidence)")
    args = p.parse_args()

    coarsen(args.infile, args.outfile, args.bin_width,
            dither=not args.no_dither, seed=args.seed)

if __name__ == "__main__":
    main()
