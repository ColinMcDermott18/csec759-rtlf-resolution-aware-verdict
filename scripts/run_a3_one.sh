#!/usr/bin/env bash
# usage: run_a3_one.sh <case> <config: baseline|full|off> <run-index/seed>
cd "$(dirname "$0")/.."
CASE=$1; CONF=$2; SEED=$3
F="Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
D="${SRC_ROOT:-datasets/A2_discrete_data}/$CASE"
if [ -f "$D/$F" ]; then SRC="$D/$F"; else SRC=$(ls "$D"/*.csv 2>/dev/null | head -1); fi
RUN="${OUT_ROOT:-raw/a3_pilot}/$CASE/${CONF}_s${SEED}"
[ -f "$SRC" ] || { echo "MISSING $SRC"; exit 2; }
[ -e "$RUN" ] && { echo "EXISTS $RUN (not overwriting)"; exit 3; }
mkdir -p "$RUN"
cp "$SRC" "$RUN/$F"
START=$(date -u +%FT%TZ); T0=$(date +%s.%N)
if [ "$CONF" = baseline ]; then
  docker run --rm -v "$PWD/$RUN":/data timing-analyzer-real /data/ 1b 1 > "$RUN/docker.out" 2>&1
  RES="$RUN/$F.result-rtlf-alpha-0-9"; TOOL=1b
else
  docker run --rm -e RTLF_SEED="$SEED" -e RTLF_RES_MODE="$CONF" \
    -v "$PWD/tools/analyzer/r-files":/analyzer/r-files:ro \
    -v "$PWD/tools/analyzer/scripts/analyzeRealMeasurements.py":/analyzer/scripts/analyzeRealMeasurements.py:ro \
    -v "$PWD/$RUN":/data timing-analyzer-real /data/ 1e 1 > "$RUN/docker.out" 2>&1
  RES="$RUN/$F.result-rtlf-alpha-0-9-res"; TOOL=1e
fi
T1=$(date +%s.%N); END=$(date -u +%FT%TZ)
{
  echo "case: $CASE"; echo "config: $CONF"; echo "tool: $TOOL"; echo "run_index_or_seed: $SEED"
  echo "note: baseline ignores the seed (original RTLF never sets one)"
  echo "start_utc: $START"; echo "end_utc: $END"
  echo "elapsed_s: $(awk -v a="$T0" -v b="$T1" 'BEGIN{printf "%.1f", b-a}')"
  echo "result_code: $(cat "$RES" 2>/dev/null || echo MISSING)"
  echo "image_id: $(docker image inspect timing-analyzer-real --format '{{.Id}}')"
  echo "input: $SRC"; echo "budget: B=10000 bootstrap, alpha 0.9% (RTLF_alpha_0_9)"
} > "$RUN/run.meta"
