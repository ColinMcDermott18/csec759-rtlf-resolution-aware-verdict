# Technical decisions (A3)

## Written 2026-10-23 (reconstructed, not logged at the time): seed for the bootstrap
- Problem: the shipped RTLF script never sets a random seed, so every bootstrap draws different thresholds (qmax). Baseline runs and prototype runs would then differ for reasons unrelated to the rule.
- Decision: the prototype reads a seed from the environment (RTLF_SEED). The baseline keeps the shipped unseeded behavior, so baseline repeats still vary.
- Evidence the change was made on or about 2026-10-13: RTLF_alpha_0_9_res.R was last modified 2026-10-13 12:17:02 -0400, and the pilot runs started 2026-10-15 (raw/a3_pilot/*/*/run.meta).
- Consequence: full_sN and off_sN with the same N share qmax, which lets the ablation replay check that labels are a pure function of the stored results.

## Written 2026-10-23 (reconstructed): how the resolution R is estimated
- R is the GCD of the gaps between consecutive distinct pooled timings (NA if any value is not an integer), not the smallest gap, because an edge can be empty at the tails and then the smallest gap is a multiple of R.
- Cutoff uvf_min = 0.5, chosen from measured data: the 20 native files have uvf >= 0.68 and the nine coarsened A2 files have uvf <= 0.025 (derived/native_resolution_scan.txt, derived/a2_cases_resolution_scan.txt).
- Result of the ablation: the uvf gate changed no label on any of the six cases; it is kept as a safety margin and tested in the planned scaling sweep.

## Written 2026-10-23 (date of decision not logged): the large evaluation campaign is deferred
- Scaling sweep and the held-out native regression over nine other MatrixSSL pairs were drafted (scripts/make_a3_cases.py in my working copy, not included) but not run. They are part of the final project. The report (Q7, Q8) says so, and the prediction row for ten native pairs in notes/10-13-2026_prediction.md was not tested in A3.

## Written 2026-10-23: package layout
- Windows-side filenames in raw/experiment2b_results/ use "_PMS_" instead of "|PMS|" because "|" cannot exist in a Windows filename; the CSV inputs are not shipped (size), their source and SHA256 are in README.md.
- Prediction file left unedited. Its prototype name "RTLF_alpha_0_res.R" means RTLF_alpha_0_9_res.R (tool code 1e).