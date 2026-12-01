#!/bin/bash
# A2 discrete-data sweep: coarsens the Exp2b MatrixSSL Bleichenbacher timing data
# at several bin widths, then runs timing-reporter on each coarsened dataset dir.
set -euo pipefail

REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
SRC_DIR="$REPO/datasets/MatrixSSL-4.6.0-Bleichenbacher"
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
OUTROOT="$REPO/datasets/A2_discrete_data"
RESULTS_ROOT="$REPO/raw/a2_discrete_data_results"

mkdir -p "$OUTROOT" "$RESULTS_ROOT"

BIN_WIDTHS=(1000 10000 25000 100000 500000)   # ns: 1us, 10us, 25us, 100us, 500us
SEEDS=(1 2 3)                                  # dither seeds, robustness check on primary case

for bw in "${BIN_WIDTHS[@]}"; do
  for seed in "${SEEDS[@]}"; do
    run_dir="$OUTROOT/coarsened_${bw}ns_seed${seed}"
    mkdir -p "$run_dir"
    outfile="$run_dir/$FILENAME"

    python3 scripts/coarsen.py "$SRC_DIR/$FILENAME" "$outfile" --bin-width "$bw" --seed "$seed"

    echo "[timing-reporter] running on $run_dir"
    timing-reporter "$run_dir/" all -d > "$RESULTS_ROOT/report_${bw}ns_seed${seed}.txt"
    timing-reporter "$run_dir/" all -n >> "$RESULTS_ROOT/report_${bw}ns_seed${seed}.txt"
  done
done

# Also keep an uncoarsened control run through the same reporter for direct
# apples-to-apples comparison (should reproduce your original Exp2b "Diff" result).
control_dir="$OUTROOT/control_uncoarsened"
mkdir -p "$control_dir"
cp "$SRC_DIR/$FILENAME" "$control_dir/"
timing-reporter "$control_dir/" all -d > "$RESULTS_ROOT/report_control.txt"
timing-reporter "$control_dir/" all -n >> "$RESULTS_ROOT/report_control.txt"

echo "Sweep complete. Reports in $RESULTS_ROOT"
