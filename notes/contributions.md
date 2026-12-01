# Contributions: final project

Solo submission: Colin McDermott (ID ID-omitted). All technical work and all runs were done by me
on my own machine. AI assistance is disclosed in `ai-use.md`. Dates come from comments in the
scripts, file modification times and `run.meta`.

| Work | Date | Evidence |
|---|---|---|
| v2 rule (threshold compared with R, no quantization gate) | 2026-11-03 | `tools/analyzer/r-files/resolution_check.R` (`label_deciles_v2`), `RTLF_alpha_0_9_res.R`, `patches/` |
| Artificial case builder: floored leak and null files at five steps | 2026-11-03 | `scripts/make_a3_cases.py`, `derived/a3_post_cases.csv` |
| Artificial runs: 15 leak files (225 runs), 30 null files (450 runs), three methods | 2026-11 | `raw/a3_heldout/`, `summary_leak_runs.csv`, `summary_runs.csv` |
| Real-software family: 33 leak and 25 null files at five steps (870 runs) | 2026-11-06 on | `scripts/make_realsw_cases.py`, `raw/a3_realsw/`, `summarize_realsw.py` |
| 500,000-row rerun of the 18 undetected real leak files (36 runs) | 2026-11-06 | `scripts/make_realsw_full.py`, `raw/a3_realsw_full/` |
| Cost and size sweep: one real file, six sizes, 36 runs | 2026-11-11 | `scripts/make_realsw_timing.py`, `raw/a3_timing/`, `summarize_timing.py` |
| Jitter check: floored artificial files plus uniform integer jitter, as wide as the step and one sixteenth of it (360 runs) | 2026-11-13 | `scripts/make_jitter_cases.py` (`--div`, `--prefix`), `raw/a3_jitter/`, `raw/a3_jitter16/`, `summarize_jitter.py`, `summarize_jitter16.sh` |
| t-test comparison on 515 file and step combinations | 2026-11-13 | `scripts/ttest_cases.py`, `derived/ttest_results.csv` |
| Mechanism check: v1, v1-threshold, v2 on the null files | 2026-12-01 | `scripts/ablation_gap_vs_threshold.R`, `derived/ablation_gap_vs_threshold_*.csv` |
| Worked examples (silent miss; borderline file p04) | 2026-12-01 | `scripts/show_example.R`, `derived/example_silent_miss.txt` |
| Report | 2026-12 | `report.pdf` |

Reused from earlier work (mine, with AI help as disclosed in those packages):

- Assignment 1: the Docker image and upstream RTLF code (`environment/`), the native
  MatrixSSL reproduction (`raw/experiment2b_results/`).
- Assignment 2: `scripts/coarsen.py` and the stored results of the coarsened cases
  (`raw/a2_discrete_data/`; the input CSVs are in the Assignment 2 package, not repeated here).
- Assignment 3: the v1 rule and `resolution_check.R` first draft, `scripts/run_a3_one.sh`,
  `scripts/replay_ablation*.R`, `scripts/make_null_case.py`, the pilot (`raw/a3_pilot/`) and its
  native null (`raw/a3_null/`), `tests/test_resolution_check.R`.

External: the RTLF artifact and datasets by Dunsche et al. (commit `e1cb0880`, Zenodo record
10817685).
