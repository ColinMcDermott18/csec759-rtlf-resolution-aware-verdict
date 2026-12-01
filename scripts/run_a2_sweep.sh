#!/bin/bash
set -euo pipefail

REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
cd "$REPO"

SRC_DIR="$REPO/datasets/MatrixSSL-4.6.0-Bleichenbacher"
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
OUTROOT="$REPO/datasets/A2_discrete_data"
DERIVED_DIR="$REPO/derived"
RESULTS_CSV="$DERIVED_DIR/a2_discrete_data_deciles.csv"
THREADS=4

mkdir -p "$OUTROOT" "$DERIVED_DIR"
echo "case,decile,flag,stat,lower,upper,verdict" > "$RESULTS_CSV"

run_case() {
  local case_dir="$1"
  local case_label="$2"

  echo ">>> [$case_label] Running RTLF"
  docker run --rm -v "$case_dir":/data timing-analyzer-real /data/ 1b "$THREADS"

  echo ">>> [$case_label] Extracting decile evidence"
  docker run --rm \
    -v "$case_dir":/data \
    -v "$REPO/scripts":/hostscripts \
    --entrypoint Rscript timing-analyzer-real \
    /hostscripts/extract_rdata.R "/data/$FILENAME.result-rtlf-alpha-0-9.RDATA" "$case_label" \
    >> "$RESULTS_CSV"
}

make_case_dir() {
  local case_label="$1"
  local bin_width="$2"   # 0 = no coarsening (control)
  local seed="$3"

  local case_dir="$OUTROOT/$case_label"
  mkdir -p "$case_dir"

  if [ "$bin_width" = "0" ]; then
    cp "$SRC_DIR/$FILENAME" "$case_dir/$FILENAME"
  else
    # Redirect coarsen.py's stdout to stderr so it doesn't get swallowed into
    # this function's captured output (only the final echo below should be captured).
    python3 scripts/coarsen.py "$SRC_DIR/$FILENAME" "$case_dir/$FILENAME" \
      --bin-width "$bin_width" --seed "$seed" 1>&2
  fi

  echo "$case_dir"
}

# --- Control ---
dir=$(make_case_dir "control" 0 0)
run_case "$dir" "control"

# --- Additional variant: 10us, single seed, prediction recorded beforehand ---
dir=$(make_case_dir "variant_10us_seed1" 10000 1)
run_case "$dir" "variant_10us_seed1"

# --- Primary failed case: 100us, 3 seeds for robustness ---
for seed in 1 2 3; do
  dir=$(make_case_dir "primary_100us_seed${seed}" 100000 "$seed")
  run_case "$dir" "primary_100us_seed${seed}"
done

# --- Extra sweep points, for locating the actual boundary (optional but useful for Q5) ---
for bw in 1000 25000 500000; do
  dir=$(make_case_dir "sweep_${bw}ns_seed1" "$bw" 1)
  run_case "$dir" "sweep_${bw}ns_seed1"
done

echo ""
echo "=== Sweep complete. Results: $RESULTS_CSV ==="
column -s, -t "$RESULTS_CSV"
