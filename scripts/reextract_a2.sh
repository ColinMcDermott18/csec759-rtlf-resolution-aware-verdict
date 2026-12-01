#!/bin/bash
set -euo pipefail
REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
cd "$REPO"
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
OUT="$REPO/derived/a2_discrete_data_deciles.csv"

echo "case,decile,flag,observed_diff_ns,threshold_ns,noise_baseline_ns,noise_modified_ns,verdict" > "$OUT"

for case in control control_run2 control_run3 sweep_1000ns_seed1 sweep_2000ns_seed1 sweep_5000ns_seed1 \
            variant_10us_seed1 sweep_25000ns_seed1 primary_100us_seed1 \
            primary_100us_seed2 primary_100us_seed3 sweep_500000ns_seed1; do
  docker run --rm \
    -v "$REPO/raw/a2_discrete_data/$case":/data \
    -v "$REPO/scripts":/hostscripts \
    --entrypoint Rscript timing-analyzer-real \
    /hostscripts/extract_rdata.R "/data/$FILENAME.result-rtlf-alpha-0-9.RDATA" "$case" >> "$OUT"
done

column -s, -t "$OUT"
