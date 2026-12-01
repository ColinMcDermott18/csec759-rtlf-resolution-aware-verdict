#!/bin/bash
# Tallies raw/a3_jitter16 (jitter one sixteenth of the step wide). summarize_jitter.py only reads
# folders named jit_*, so this links the jit16_* folders under that name in a temporary directory.
cd "$(dirname "$0")/.."
T=$(mktemp -d)
for d in raw/a3_jitter16/runs/jit16_*; do ln -s "$PWD/$d" "$T/jit_${d##*/jit16_}"; done
python3 scripts/summarize_jitter.py "$T"
rm -rf "$T"
