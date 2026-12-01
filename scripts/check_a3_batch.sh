#!/bin/bash
# usage: scripts/check_a3_batch.sh JOBS_FILE OUT_ROOT  (writes OUT_ROOT/failed.txt)
JOBS=$1; OUT=$2; : > "$OUT/failed.txt"; ok=0
while read -r c m s; do
  f="$OUT/$c/${m}_s$s/run.meta"
  rc=$(grep -h result_code "$f" 2>/dev/null | awk '{print $2}')
  case "$rc" in 10|11|12) ok=$((ok+1)) ;; *) echo "$c $m $s" >> "$OUT/failed.txt" ;; esac
done < "$JOBS"
echo "valid results: $ok of $(wc -l < "$JOBS"); failed list: $OUT/failed.txt ($(wc -l < "$OUT/failed.txt") lines)"
