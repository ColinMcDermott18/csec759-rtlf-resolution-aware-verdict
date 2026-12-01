#!/bin/bash
# usage: scripts/run_a3_batch.sh JOBS_FILE OUT_ROOT [PAR]
JOBS=$1; export OUT_ROOT=$2; PAR=${3:-8}
export SRC_ROOT=${SRC_ROOT:-datasets/A3_cases}
mkdir -p "$OUT_ROOT"
run_one() { scripts/run_a3_one.sh "$1" "$2" "$3" > /dev/null 2>&1; }
export -f run_one
xargs -P "$PAR" -L 1 bash -c 'run_one $0 $1 $2' < "$JOBS"
echo "batch finished $(date -u +%FT%TZ)"
