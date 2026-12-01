# RTLF resolution-aware verdict (v2): final project package

CSEC 759.01, Fall 2026. Colin McDermott (solo), student ID ID-omitted.

Baseline: M. Dunsche, M. Maehren, N. Erinola, R. Merget, N. Bissantz, J. Somorovsky, J. Schwenk,
"With Great Power Come Great Side Channels: Statistical Timing Side-Channel Analyses with Bounded
Type-1 Errors", USENIX Security 2024. Tool: RTLF (R-Time-Leak-Finder).

This package holds the source changes, scripts, stored results and notes behind `report.pdf`. The
project adds a resolution-aware verdict, v2, that returns Inconclusive (exit code 12) instead of a
silent No Diff when the timer step reaches the bootstrap noise threshold.

## Versions and upstream

- Upstream artifact: GitHub `RUB-NDS/Artifacts-With-Great-Power-Come-Great-Side-Channels`,
  commit `e1cb08804029775cc0f19a2ace2fd2d65d8a8eff`. Data: Zenodo record 10817685
  (DOI 10.5281/zenodo.10817684, as given in the upstream README).
- Docker image `timing-analyzer-real`, image ID
  `sha256:2b81f6f93bc98de880438bdf8494fd4c7300b049ca1f7e105e29bf40d77b635f`. All 2,041 `image_id`
  entries in the `run.meta` files under `raw/` record this one ID.
- `environment/`: `versions.txt` (host: R 4.5.2, Python 3.14.4, Docker 29.7.2; inside the image
  `timing-analyzer-real`: R 4.3.1, Python 3.11.14), `system_info.txt` (hardware), `dockerfiles/`
  (the upstream Dockerfiles), `image_RTLF_alpha_0_9.R` (a copy of the baseline script as it is in
  the image) and `docker_image.md` (the one change to the baseline script inside the image). All
  runs in `raw/` were made inside the image. The summary scripts in the quick start below run on
  the host.
- `patches/` holds the diffs of my changes against upstream. The modified analyzer files are in
  `tools/analyzer/`. The main change is `resolution_check.R` (the labelling rules) and
  `RTLF_alpha_0_9_res.R` (the modified analyzer). Code I wrote and code I reused or modified
  are listed in `notes/contributions.md`.

## Where the course's folders are

| Required item | Here |
|---|---|
| `report.pdf` | `report.pdf` |
| `src/` or `patches/` | `patches/`, `tools/analyzer/` |
| `environment/` | `environment/` |
| `cases/` | Case indexes with IDs, source files and steps: `derived/a3_post_cases.csv`, `a3_realsw_cases.csv`, `a3_realsw_full_cases.csv`, `a3_timing_cases*.csv`, `a3_jitter_cases.csv`, `a3_jitter16_cases.csv`. The input CSVs are not shipped (size); `scripts/make_*.py` rebuild them from the Zenodo data. `cases/` itself holds the Assignment 2 case index (`case_index.csv`) and two small diffs from that work |
| `tests/` | `tests/test_resolution_check.R` (the v1 rule, from Assignment 3) and `tests/test_resolution_check_v2.R` (the v2 rule: a decile that already differs stays Diff, threshold at or below k times R gives Inconclusive, above gives No Diff, R missing gives No Diff). Both are run in quick-start item 5. Replay self-checks are in `scripts/replay_ablation*.R`; the v2 identity check is quick-start item 3 |
| `scripts/` | Case builders, runners, summarizers, replay and check scripts |
| `raw/`, `derived/` | Stored per-run results and run metadata; tables built from them. No run failed; every `failed.txt` is empty |
| `notes/` | `ai-use.md`, `contributions.md`, `decisions.md`, `dataset_checksums.txt` |

## Quick start (no Docker, no Zenodo data, a few seconds each)

Run from the package root. These read stored results only.

1. A worked example: the same file at the native timer and at a 1024-tick step.
   `Rscript scripts/show_example.R raw/a3_heldout/leak/lk_500k-shift-1pct_it152_L1024/full_s1/*.RDATA`
   Expected: `R = 1024  uvf = 0.00029`, then nine deciles with gap 0, threshold 1024 at deciles 1
   and 8 and 0 elsewhere, RTLF `No Diff` and v1 and v2 `Inconclusive` at every decile. The same
   command with `_L0` shows gaps of 28 to 32 and `Diff` everywhere. Saved output:
   `derived/example_silent_miss.txt`.
2. The cost table.
   `python3 scripts/summarize_timing.py raw/a3_timing/runs`
   Expected: `runs read: 36; invalid exit codes: 0`, and at 150,000 rows per class baseline
   670.0 s, v2 666.1 s (ratio 0.9941, -0.59%).
3. The identity check behind the mechanism table: v2 and v1-threshold give the same file verdict.
   `awk -F, 'FNR>1 && $6!=$7' derived/ablation_gap_vs_threshold_*.csv | wc -l`
   Expected: `0`.
4. The Assignment 3 replay self-checks.
   `Rscript scripts/replay_ablation.R`
   Expected: `TRUE` for each self-check (full replay equals the stored labels, `full_sN` and
   `off_sN` share thresholds, off replay equals the stored off labels).
5. The unit tests of the labelling rules (no data needed).
   `Rscript tests/test_resolution_check.R` prints `all resolution_check tests passed`;
   `Rscript tests/test_resolution_check_v2.R` prints `all v2 tests passed`.

## Report item, command, output

| Report item | Command | Output |
|---|---|---|
| Table 1 (Botan Lucky13 null thresholds, step 1024) | `Rscript scripts/qmax_by_file.R raw/a3_realsw/runs/rn_botan_L_p*_L1024/full_s1/*.RDATA` | terminal |
| Section 3.4 example: a native-timer null file where v1 reports Inconclusive | `Rscript scripts/show_example.R raw/a3_heldout/null_family/nul_f1a-same-mean_it152_L0/full_s1/*.RDATA` | terminal |
| Silent-miss example (not in the report; quick-start item 1) | `Rscript scripts/show_example.R <full_s1 RDATA file>` | terminal; `derived/example_silent_miss.txt` |
| Section 5.5, borderline file p04: gap 7163 at decile 4, seeded threshold 7341.5 | `Rscript scripts/show_example.R raw/a3_realsw/runs/rl_gnutls_P_p04_L0/full_s1/*.RDATA`. The unseeded baseline run is in `raw/a3_realsw/runs/rl_gnutls_P_p04_L0/baseline_s1/`; `show_example.R` does not read it | terminal |
| Table 3, artificial leaks per step | `python3 scripts/summarize_leak.py raw/a3_heldout/leak` | `raw/a3_heldout/leak/summary_leak_runs.csv` |
| Artificial nulls (Section 5.1, Table 6) | `python3 scripts/summarize_a3_batch.py raw/a3_heldout/null_family` | `raw/a3_heldout/null_family/summary_runs.csv` |
| Table 4, real nulls; real leaks | `python3 scripts/summarize_realsw.py raw/a3_realsw/runs` | `raw/a3_realsw/runs/summary_realsw_runs.csv` |
| 500,000-row rerun | `python3 scripts/summarize_realsw_full.py raw/a3_realsw_full raw/a3_realsw/runs/summary_realsw_runs.csv` | terminal |
| Table 6, mechanism check | `Rscript scripts/ablation_gap_vs_threshold.R raw/a3_heldout/null_family/*/full_s1/*.RDATA > derived/ablation_gap_vs_threshold_heldout_null.csv`; same with `raw/a3_realsw/runs/rn_*/full_s1/*.RDATA` into `..._real_null.csv` | the two CSVs in `derived/`. The rows can come out in a different order than in the saved files; `diff <(sort new.csv) <(sort derived/<file>.csv)` shows no difference |
| Table 7, cost | `python3 scripts/summarize_timing.py raw/a3_timing/runs` | terminal; `derived/timing_runs.txt` |
| t-test comparison | `python3 scripts/ttest_cases.py` (needs `datasets/A3_cases`, not shipped; numpy) | `derived/ttest_results.csv`, `derived/ttest_summary.txt` |
| Table 5, jitter check, jitter as wide as the step | `python3 scripts/summarize_jitter.py raw/a3_jitter/runs` | terminal |
| Table 5, jitter check, jitter one sixteenth of the step | `bash scripts/summarize_jitter16.sh` (links the `jit16_` folders under the `jit_` name that `summarize_jitter.py` expects) | terminal |
| Pilot (A3): seeds, thresholds, verdicts | `Rscript scripts/summarize_a3_pilot.R`, `Rscript scripts/summarize_a3_null.R` | `derived/a3_pilot_*.csv`, `derived/a3_null_*.csv` |
| Pilot (A3): switching off v1's gates | `Rscript scripts/replay_ablation.R`, `Rscript scripts/replay_ablation_null.R` | `derived/a3_ablation_replay.csv`, `derived/a3_null_ablation_replay.csv` |
| v2 regression checks | `Rscript scripts/replay_v2.R raw/a3_pilot raw/a3_null raw/a3_post_gt` (rewrites `raw/a3_post_gt/v2_replay.csv`; the result is identical to the stored file; last line `v1 reproduces stored labels in all runs: TRUE`); `Rscript scripts/compare_v2.R <v2_s1 RDATA> <full_s1 RDATA of the same case>`, for example with `X=raw/a3_heldout/leak/lk_500k-shift-1pct_it152_L1024` the arguments `$X/v2_s1/*.RDATA $X/full_s1/*.RDATA` | `raw/a3_post_gt/v2_replay.csv`; terminal: `dec, t, qmax identical to the full run: TRUE`, `v2 labels equal the replay of that run: TRUE`, then the labels (nine `Inconclusive` for this case) |

Method names in `raw/`: `baseline_s1` is the original RTLF script (it sets no seed), `full_s1` is v1
(the Assignment 3 rule), `v2_s1` is v2. v1 and v2 use `RTLF_SEED=1`, so they share bootstrap draws.
The mode is set with `RTLF_RES_MODE` (`full`, `no_uvf`, `no_r`, `off`, `v2`).

## Folders in `raw/`

- `a3_heldout/leak`, `a3_heldout/null_family`: artificial leak (15 files) and null (30 files)
  runs at five steps, three methods.
- `a3_realsw/runs`: real software, 33 leak and 25 null files at five steps. Case names are `rl_`
  (leak) or `rn_` (null), library, attack (B Bleichenbacher, L Lucky13, P padding oracle), file
  number and `_L<step>`.
- `a3_realsw_full`: rerun of the 18 real leak files that v2 did not detect at the native timer
  in the 50,000-row batch (selection rule in `scripts/make_realsw_full.py`).
- `a3_timing`: cost sweep on one real file, six sizes from 500 to 150,000 rows per class.
- `a3_jitter`, `a3_jitter16`: jitter check on the floored artificial files, with uniform integer
  jitter as wide as the step (`a3_jitter`) and one sixteenth of the step wide (`a3_jitter16`).
  180 runs each (45 files at steps 256 and 1024, baseline and v2).
- `a3_pilot`, `a3_null`: the Assignment 3 pilot and its native null.
- `a3_post_gt`: the first post-Assignment-3 check: runs on two ground-truth files (`gt_samexy_15k_it987`,
  `gt_samexy_500k_it987`) and on `primary_100us_seed1`, the launcher logs, and `v2_replay.csv`.
- `a2_discrete_data`, `experiment2b_results`, `smoke_test`: Assignment 1 and 2 material, kept
  for provenance, not used for the final results. The large input CSVs of `a2_discrete_data`
  (about 200 MB) are not repeated here; they are in the Assignment 2 package. Its stored results
  are.

## Rerunning RTLF itself

Needs Docker with the image `timing-analyzer-real` (`environment/docker_image.md`) and the
Zenodo data (record 10817685; names, sizes and SHA256 of the downloaded archives are in
`notes/dataset_checksums.txt`). The modified R files are mounted over `/analyzer/r-files` at run
time, so v1 and v2 need no image rebuild.

- One run: `scripts/run_a3_one.sh <case> <baseline|full|off|v2> <seed>`, with `SRC_ROOT` and
  `OUT_ROOT` set. It refuses to overwrite an existing run.
- Batches: `scripts/run_a3_batch.sh JOBS_FILE OUT_ROOT [PAR]`, then
  `scripts/check_a3_batch.sh JOBS_FILE OUT_ROOT`.
- The Assignment 2 scripts (`reconstruct_run_meta.sh`, `reextract_a2.sh`, `replay_gap.sh`,
  `run_a2_boundary_narrow.sh`, `run_a2_sweep.sh`, `run_coarsening_sweep.sh`, `run_logged_case.sh`,
  `summarize_a2.py`) contain the repository path `~/Artifacts-With-Great-Power-Come-Great-Side-Channels`.
  No other script does.
- Runtime: about 5 s for a 500-row case, 100 s at 30,000 rows per class, 190 s at 50,000 and about
  11 minutes at 150,000. The whole campaign took many hours.

## Known limitations

See Section 6 of the report. In short: real-software results are a single run per method;
baseline is unseeded while v1 and v2 use seed 1; real files were tested up to a step of 1024
ticks; `scripts/ttest_cases.py` cannot be rerun from this package without the Zenodo data.

## Use of AI tools

See `notes/ai-use.md`.
