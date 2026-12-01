#!/bin/bash
REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
cd "$REPO"
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
SRC="datasets/MatrixSSL-4.6.0-Bleichenbacher/$FILENAME"
declare -A BW=( [control]=0 [variant_10us_seed1]=10000 [primary_100us_seed1]=100000
  [primary_100us_seed2]=100000 [primary_100us_seed3]=100000 [sweep_1000ns_seed1]=1000
  [sweep_2000ns_seed1]=2000 [sweep_5000ns_seed1]=5000 [sweep_25000ns_seed1]=25000
  [sweep_500000ns_seed1]=500000 )
declare -A SEED=( [control]=- [variant_10us_seed1]=1 [primary_100us_seed1]=1
  [primary_100us_seed2]=2 [primary_100us_seed3]=3 [sweep_1000ns_seed1]=1
  [sweep_2000ns_seed1]=1 [sweep_5000ns_seed1]=1 [sweep_25000ns_seed1]=1 [sweep_500000ns_seed1]=1 )

for c in "${!BW[@]}"; do
  d="raw/a2_discrete_data/$c"
  {
    echo "case: $c"
    echo "bin_width_ns: ${BW[$c]}"
    echo "seed: ${SEED[$c]}"
    echo "rtlf_tool: 1b (RTLF_alpha_0_9.R, alpha = 0.9%, B = 10000), threads: 4"
    if [ "${BW[$c]}" = "0" ]; then
      echo "prep_command: cp \"$SRC\" <case_dir>/"
    else
      echo "prep_command: python3 scripts/coarsen.py \"$SRC\" <case_dir>/$FILENAME --bin-width ${BW[$c]} --seed ${SEED[$c]}"
    fi
    echo "rtlf_command: docker run --rm -v <case_dir>:/data timing-analyzer-real /data/ 1b 4"
    echo "driver: scripts/run_a2_sweep.sh or scripts/run_a2_boundary_narrow.sh"
    echo "input_csv_mtime: $(date -u -r "$d/$FILENAME" +%FT%TZ)"
    echo "result_mtime (approx. end): $(date -u -r "$d/$FILENAME.result-rtlf-alpha-0-9" +%FT%TZ)"
    echo "rtlf_result_code: $(cat "$d/$FILENAME.result-rtlf-alpha-0-9")"
    echo "NOTE: reconstructed afterwards from file timestamps and driver scripts;"
    echo "      original console output was not captured for this run."
  } > "$d/run_meta.txt"
done
echo "# control: input CSV was re-copied (identical SHA-256) by the second sweep run after RTLF had already" >> raw/a2_discrete_data/control/run_meta.txt
echo "# finished, so input_csv_mtime is later than result_mtime. Its true start time is unknown." >> raw/a2_discrete_data/control/run_meta.txt
