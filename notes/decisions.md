# Technical decisions: final project

Dates come from comments in the scripts, file modification times and `run.meta`.

## 1. 2026-11-03: replace v1 with v2

- Problem: on the held-out artificial null files, v1 (the Assignment 3 rule) reported Inconclusive
  on 30 of 30 files at the native timer, where R = 2 and the thresholds are far above R. The
  Assignment 3 pilot had not shown this: its native null was reported No Diff, and switching off
  either of v1's gates changed no verdict.
- Cause: v1 compares the observed gap with R. On a true null the observed gaps are small by
  design, so "gap no larger than R" is normal whether or not the timer is too coarse.
- Decision: v2 compares the bootstrap threshold with R and drops the quantization gate. Per
  decile: Diff if the gap exceeds the threshold, otherwise Inconclusive if the threshold is no
  larger than R, otherwise No Diff.
- Check: v1-threshold (v1 with the threshold in place of the gap and the gate kept) gives the same
  file verdict as v2 on all 275 null file and step combinations
  (`derived/ablation_gap_vs_threshold_heldout_null.csv`, `..._real_null.csv`; the `awk` check in
  the README prints 0). So the comparison, not the gate, removes the false verdicts.
- Consequence: v2 reports Inconclusive on a true null once the threshold is no larger than the
  step. I expected this: `notes/earlier/10-13-2026_prediction.md` (the 10/20 section, written before the null
  runs) says Inconclusive on a true null at a coarse resolution is by design.
- Reversal: in Assignment 3 I had rejected a suggestion to compare the threshold with R. The data
  above are the reason I now use it.
- Files: `tools/analyzer/r-files/resolution_check.R`, `RTLF_alpha_0_9_res.R`; both have a
  modification time of 2026-11-03 09:23 and were not modified afterwards.

## 2. 2026-11-06: real-software family as the final test

- Decision: use real timings from the authors' artifact as the final test, with labels at the
  library and attack level taken from the paper's code review (not from RTLF's output), and null
  files made by splitting one class of a file in half at random (seeded). Rows are a seeded random
  subsample of 50,000 per class. MatrixSSL is excluded because Assignments 2 and 3 were built
  around it.
- v2 existed before these runs started, so the real family is a final test and the artificial
  family is development data for v2.
- Files: `scripts/make_realsw_cases.py`, `raw/a3_realsw/`.

## 3. 2026-11-06: rerun the undetected real leak files with all rows

- Question: were the No Diff results on leak-labelled files caused by too few rows?
- Decision: rerun every real leak file that v2 did not detect at the native timer, with all rows,
  by a rule fixed beforehand (no hand-picking), baseline and v2.
- Result: 6 of the 18 became Diff and 12 stayed No Diff, with baseline and v2 agreeing.
- Files: `scripts/make_realsw_full.py`, `raw/a3_realsw_full/`.

## 4. Seeds (unchanged from Assignment 3)

Baseline runs keep the shipped unseeded behavior. v1 and v2 read `RTLF_SEED` (seed 1), so they
share bootstrap draws and differ only in the labelling rule. One real file (p04, GnuTLS padding
oracle, native timer) is Diff for baseline and No Diff for v2: the same gap (7163) falls between
two bootstrap thresholds (6906 and 7342). I report this as a borderline file, not as a rule
failure (report Section 5.5).

## 5. Baseline script in the Docker image

The image's copy of `RTLF_alpha_0_9.R` has `library(dplyr)` in place of `library(tidyverse)`,
because tidyverse did not build in the image (Assignment 1 debugging log). See
`environment/docker_image.md`.

## 6. 2026-11-13: test whether jitter breaks the rule

- Question: flooring leaves a common step that R measures. A real timer may add noise, so R may be
  wrongly estimated as 1 while the data stay coarse. Would v2 then miss leaks silently?
- Decision: add uniform integer jitter to every value of the floored artificial files (leak and
  null) at steps 256 and 1024, at two widths (one step, and one sixteenth of a step), and run
  baseline and v2 with seed 1. I did not run new bootstraps for any other purpose.
- Result: with jitter as wide as the step, baseline detects 15 of 15 leaks at both steps and v2
  agrees; both report No Diff on all 30 nulls. With jitter of a sixteenth of the step, baseline
  detects 15 of 15 at 256 and 13 of 15 at 1024; v2 agrees and reports Inconclusive on the two it
  misses. v2 reports Inconclusive on 19 of 30 nulls at 256 and 17 of 30 at 1024. No silent miss
  appeared. Not tested: other jitter distributions, jitter wider than a step, non-uniform steps.
- Files: `scripts/make_jitter_cases.py`, `raw/a3_jitter/`, `raw/a3_jitter16/`,
  `scripts/summarize_jitter.py`, `scripts/summarize_jitter16.sh`.

## 7. Not done

Assignment 3 deferred a held-out native regression over nine other MatrixSSL pairs. It was not
run in the final project: no MatrixSSL pair was run at all, and MatrixSSL is excluded from the
final evaluation (decision 2). The native-timer runs on the real-software family are the check
that v2 agrees with baseline when the timer is native: on the 33 real leak files baseline reports
Diff on 16 and v2 on 15, and the one difference is the borderline file p04 (report Section 5.5).
