09/25/2026 -- Discrete data coarsening experiment: prediction and outcome



**Baseline**

Prior investigation confirmed that:

* Control (native nanosecond (ns) resolution timing data, MatrixSSL-4.6.0 Bleichenbacher, "Invalid TLS version in Premaster Secret" vs "Correctly formatted PKCS #1 v 1.5 message" pair): 

  * RTLF with an alpha=0.9 computes a "Diff" verdict. Decile 10 is flagged as "Diff" (flag=1); deciles 20-90 are flagged as "No Diff" (flag=0).
* Primary failed case (100us bin-width coarsening, 3 dither seeds):

  * Verdict: No Diff on all three dither seeds -- no results were flipped.
* Mean difference between BASELINE (correctly formatted PKCS message) and MODIFIED (invalid TLS variant) classes across 500,000 samples each:

  * Difference \~23,474ns (\~23.5us). This was computed from raw class means and used as the anchor for picking bin widths (incorrect choice, see below)



**Prediction**

* At a 10us bin width, RTLF would still most likely detect the timing difference ("Diff" verdict) because 10us (10,000ns) is well under half of the \~23,474ns overall mean difference between the classes. It was assumed that coarsening would need to approach the full effect size before erasing any signals of timing differences.



**Observed Result** 

* 10us variant: verdict flipped to "No Diff." Decile 10 flag flipped from a 1 to 0. Our prediction was disproved as detection failed at a bin width \~2.3x smaller than the overall mean differenc between classes.



**Why was the prediction wrong?**

* The 23,474ns value is the difference in *overall means* across all 500,000 samples per class (baseline and modified). This value was dominated by a long right tail of the timing distribution (max values reached 69-73 ms against the \~17ms mean). It is not the quantity RTLF's detection tool actuallyt depends on.
* RTLF's decision ruile for this pair fires at decile 10 (10th percentile quantile of the timing distributuion). The control's raw stat value at decile 10 is \~2045 ns (\~2us), which is about 11x smaller than the overall mean difference. Coarsening at 10us bins (5x the actual gap in decile 10) is more than sufficient to collapse the quantile-level distinction, even though its far below the mean-difference figure.



**Corrected Understanding:**

* The discrete-data failure boundary tracks the true per-decile effect size that RTLF's quantile-based decision ruile actuall detects (2us here), not the coarser mean gap which is dominated by noise. Follow up sweep points at 1us (Diff), and 25us/100us/500us (No diff) create a range between 1us and 10us, consistent with a \~2us true signal.



---

**Addendum (10/03/2026) -- corrections and later findings**

*The text above is unchanged from 09/25/2026. This section records what later evidence corrected.*
* **alpha:** "alpha=0.9" is the script name (RTLF_alpha_0_9.R); the actual type-1 error bound is 0.9% (0.009).
* **2045 ns is not the signal:** reading RTLF_alpha_0_9.R showed its output is list(dec, t, qmax, maxq1, maxq2). The 2045 ns value is qmax, the decile-10 noise threshold. The observed decile-10 gap is t = 3554 ns, which is why decile 10 was flagged (3554 > 2045). Corrected ratios: the mean gap is \~6.6x the real gap (not 11x), and 10us bins are \~2.8x the gap (not 5x). The prediction is still disproved, for the same underlying reason: the mean difference was the wrong yardstick.
* **Mechanism:** in every No Diff case, the observed decile-10 gap is 0, because both classes' 10th-percentile values round into the same bin. RTLF flags only if gap > threshold (strict), so a gap of 0 can never be flagged.
* **Boundary narrowed (09/30/2026):** 2,000 ns and 5,000 ns runs were both Diff, so the boundary is between 5,000 and 10,000 ns (seed 1), not 1us-10us. Results near the boundary are single-seed and may vary with the dither seed.
* **Evidence:** derived/a2_discrete_data_deciles.csv, derived/a2_case_summary.csv, scripts/replay_gap.sh.
