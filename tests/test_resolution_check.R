# Unit test for resolution_check.R (base R only, no Docker, no RTLF).
# Run from the repo root:  Rscript tests/test_resolution_check.R
source("tools/analyzer/r-files/resolution_check.R")

set.seed(1)
coarsen <- function(raw, w) floor((raw + runif(length(raw), 0, w)) / w) * w
native_a <- round(rlnorm(200000, meanlog = 13, sdlog = 0.3))
native_b <- round(rlnorm(200000, meanlog = 13, sdlog = 0.3))

# 1. Native-resolution integer timings: R = 1
stopifnot(resolution_info(native_a, native_b)$R == 1)

# 2. Coarsened to 100,000 ns: R is recovered exactly and uvf is tiny
r100 <- resolution_info(coarsen(native_a, 1e5), coarsen(native_b, 1e5))
stopifnot(r100$R == 1e5, r100$uvf < 0.01)

# 3. Non-integer timings: no estimate
stopifnot(is.na(resolution_info(c(1.5, 2.5), c(3.5, 4.5))$R))

# 4. Decision rule
z <- rep(0, 9)
# 4a. coarse data, nothing flagged, gaps <= R: every decile Inconclusive
stopifnot(all(label_deciles(z, c(0,0,1e5,0,0,0,0,0,0), 1e5, 0.0004) == "Inconclusive"))
# 4b. a flagged decile stays Diff
lab <- label_deciles(c(1,0,0,0,0,0,0,0,0), c(5e5,0,0,0,0,0,0,0,0), 1e5, 0.0004)
stopifnot(lab[1] == "Diff", lab[2] == "Inconclusive")
# 4c. unflagged decile whose gap exceeds R is a real No Diff
stopifnot(label_deciles(z, rep(3e5, 9), 1e5, 0.0004)[1] == "No Diff")
# 4d. native-resolution data (uvf above the cutoff): never relabeled
stopifnot(all(label_deciles(z, rep(0, 9), 1, 0.84) == "No Diff"))
# 4e. ablations: without the uvf gate, native data IS relabeled; without the R test, all unflagged deciles are
stopifnot(all(label_deciles(z, rep(0, 9), 1, 0.84, use_uvf = FALSE) == "Inconclusive"))
stopifnot(label_deciles(z, rep(3e5, 9), 1e5, 0.0004, use_r = FALSE)[1] == "Inconclusive")
# 4f. R unknown: unchanged RTLF behavior
stopifnot(all(label_deciles(z, rep(0, 9), NA_real_, 0.0004) == "No Diff"))

cat("all resolution_check tests passed\n")
