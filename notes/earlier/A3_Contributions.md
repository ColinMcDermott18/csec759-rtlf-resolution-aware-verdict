# Contributions (A3)

Solo submission: Colin McDermott (ID ID-omitted). All technical work and all runs were done by me on my own machine; AI assistance is disclosed in `ai-use.md`.

| Work | Evidence |
|---|---|
| Resolution estimate and decile labeling rule (R = GCD of gaps, uvf gate, Inconclusive label) | patches/resolution_check.R.NEW (tools/analyzer/r-files/resolution_check.R) |
| Integration into RTLF and exit codes 11/12/10 | patches/RTLF_alpha_0_9_res.diff, patches/readRData_res.diff, patches/analyzeRealMeasurements.diff |
| Unit and mechanism tests | tests/test_resolution_check.R |
| Run harness and run metadata | scripts/run_a3_one.sh, scripts/run_a3_pilot.sh, raw/a3_pilot/*/*/run.meta |
| Pilot runs (36) | raw/a3_pilot/, derived/a3_pilot_runs.csv, derived/a3_pilot_deciles.csv |
| Null cases and runs (18) | scripts/make_null_case.py, raw/a3_null/, derived/a3_null_runs.csv, derived/a3_null_deciles.csv |
| Ablation by replay | scripts/replay_ablation.R, scripts/replay_ablation_null.R, derived/a3_ablation_replay.csv, derived/a3_null_ablation_replay.csv |
| Predictions written before runs | notes/10-13-2026_prediction.md (10/13 pilot; 10/20 null cases) |
| Report | report.pdf |

Reused from earlier work: A2 coarsening script and cases (scripts/coarsen.py, raw/a2_discrete_data/), A1 native verdicts (raw/experiment2b_results/, derived/experiment2b_final_table.txt), the Docker image and upstream RTLF code (environment/upstream_url.txt, upstream_commit.txt).