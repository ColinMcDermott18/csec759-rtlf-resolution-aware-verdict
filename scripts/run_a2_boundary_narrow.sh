#!/bin/bash
set -euo pipefail

REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
cd "$REPO"

SRC_DIR="$REPO/datasets/MatrixSSL-4.6.0-Bleichenbacher"
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
OUTROOT="$REPO/datasets/A2_discrete_data"
RESULTS_CSV="$REPO/derived/a2_discrete_data_deciles.csv"
THREADS=4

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
  local bin_width="$2"
  local seed="$3"

  local case_dir="$OUTROOT/$case_label"
  mkdir -p "$case_dir"

  python3 scripts/coarsen.py "$SRC_DIR/$FILENAME" "$case_dir/$FILENAME" \
    --bin-width "$bin_width" --seed "$seed" 1>&2

  echo "$case_dir"
}

for bw in 2000 5000; do
  dir=$(make_case_dir "sweep_${bw}ns_seed1" "$bw" 1)
  run_case "$dir" "sweep_${bw}ns_seed1"
done

echo ""
echo "=== Boundary-narrowing runs complete. Appended to: $RESULTS_CSV ==="
column -s, -t "$RESULTS_CSV"
