# Precition wrote before any prototype runs
Exit codes: 10 = No Diff, 11 = Diff, 12 = Inconclusive (new exit code for A3)
Baseline: RTLF_alpha_0_9.R (tool 1b). Prototype = RTLF_alpha_0_res.R (tool 1e), RTLF_RES_MODE=FULL

| Case | Baseline Code | Prototype Code | Why |
|------|----------|-----------|-----|
| primary_100us seeds 1-3 | 10 | 12 | A2: all decile gaps 0, R = 100000, uvf tiny |
| variant_10us seed 1 | 10 | 12 | A2: decile-10 gap 0, R = 10000 |
| control (native) | 11 | 11 | uvf ~0.84 so the check never applies; decile 10 flagged |
| regression: 5,000 ns | 11 | 11 | decile 10 already flagged, Diff takes priority |
| regression: ten native MatrixSSL pairs | A1 verdicts | identical dec, t, qmax, exit codes | uvf gate keeps the rule off |

Ablation predictions (RTLF_RES_MODE):

- no_uvf on native pairs: Uncertain. I predict no change but there is a possibility of some decile having t<=1ns.
- no_r on primary_100us: same exit code 12 as full, every unflagged decile should already have t <= R
- off: identical to baseline on every case

Expected result justification is idependent of the tool. Coarsening is a deterministic floor of the same data.




# 10/20/26- Null Case Predictions (Recorded before null-case trials run)
- Data: the BASELINE rows of the Invalid_TLS_version vs. Correctly_Formatted pair, shuffled and split in half so both classes come from the same distribution (250,000 per class)
- Native Resolution: baseline No Diff (10) and prototype No Diff (10) in all 3 runs, 0 Inconclusive (12) deciles. The uvf of 0.84 should keep the gate off and any unflagged t values should be well above R=2.
- Coarsened to 100,000 ns: baseline No Diff (10) and prototype Inconclusive (12) in all 3 runs with at least 7 of the 9 deciles reporting Inconclusive, because most gaps shoudl be 0 or one bucket.
- I do not expect the uvf gate to make a difference on the native null either.

Inconclusive on a true null at a coarse resolution is by design, as the rule cannot tell "no leak" from "leak hidden by timer." The tradeoff for using the rule is an Inconclusive report where there is truly nothing to find.