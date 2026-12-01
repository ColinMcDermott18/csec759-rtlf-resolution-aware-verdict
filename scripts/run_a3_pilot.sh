#!/usr/bin/env bash
# DRY=1 prints the job list only. PAR=<parallel jobs, default 8>.
cd "$(dirname "$0")/.."
PAR=${PAR:-8}
CASES="primary_100us_seed1 variant_10us_seed1 control sweep_5000ns_seed1"
mkdir -p raw/a3_pilot; JOBS=raw/a3_pilot/jobs.txt; : > "$JOBS"
for c in $CASES; do for conf in baseline full off; do for s in 1 2 3; do echo "$c $conf $s" >> "$JOBS"; done; done; done
if [ "${DRY:-0}" = 1 ]; then cat "$JOBS"; wc -l "$JOBS"; exit 0; fi
xargs -P "$PAR" -L1 scripts/run_a3_one.sh < "$JOBS"
