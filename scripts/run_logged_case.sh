#!/bin/bash
# Usage: scripts/run_logged_case.sh <case_label> <bin_width_ns, 0 = native> <seed>
set -uo pipefail
REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
cd "$REPO"
case_label=$1; bw=$2; seed=$3
FILENAME="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
SRC="datasets/MatrixSSL-4.6.0-Bleichenbacher/$FILENAME"
DIR="$REPO/raw/a2_discrete_data/$case_label"
META="$DIR/run_meta.txt"
LOG="$DIR/run_stdout_stderr.log"

[ -e "$DIR" ] && { echo "$DIR already exists; refusing to overwrite" >&2; exit 1; }
mkdir -p "$DIR"

{
  echo "case: $case_label"
  echo "bin_width_ns: $bw"
  echo "seed: $seed"
  echo "rtlf_tool: 1b (RTLF_alpha_0_9.R, alpha = 0.9%, B = 10000)"
  echo "threads: 4"
  echo "image_id: $(docker image inspect timing-analyzer-real --format '{{.Id}}')"
  echo "host: $(hostname)"
} > "$META"

if [ "$bw" = "0" ]; then
  echo "prep_command: cp \"$SRC\" \"$DIR/$FILENAME\"" >> "$META"
  cp "$SRC" "$DIR/$FILENAME"
else
  echo "prep_command: python3 scripts/coarsen.py \"$SRC\" \"$DIR/$FILENAME\" --bin-width $bw --seed $seed" >> "$META"
  python3 scripts/coarsen.py "$SRC" "$DIR/$FILENAME" --bin-width "$bw" --seed "$seed" >> "$LOG" 2>&1
fi

echo "rtlf_command: docker run --rm -v $DIR:/data timing-analyzer-real /data/ 1b 4" >> "$META"
echo "start_utc: $(date -u +%FT%TZ)" >> "$META"
docker run --rm -v "$DIR":/data timing-analyzer-real /data/ 1b 4 >> "$LOG" 2>&1
echo "docker_exit_status: $?" >> "$META"
echo "end_utc: $(date -u +%FT%TZ)" >> "$META"
echo "rtlf_result_code: $(cat "$DIR/$FILENAME.result-rtlf-alpha-0-9" 2>/dev/null || echo MISSING)" >> "$META"
cat "$META"
