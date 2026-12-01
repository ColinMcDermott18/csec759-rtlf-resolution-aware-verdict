# resolution_check.R
# A3 prototype for CSEC 759 (Colin McDermott). NEW CODE: not part of the upstream RTLF artifact.
#
# Idea: RTLF reports "No Diff" both when two classes are identical and when a real
# difference was rounded away by a coarse timer. This file adds the information RTLF lacks:
# an estimate of the measurement resolution R, used to relabel unflagged deciles.
#
# Per-decile rule, applied AFTER RTLF's own decision (dec, t, qmax are unchanged):
#   Diff          if dec[l] > 0                    (RTLF flagged t[l] > qmax[l])
#   Inconclusive  if dec[l] == 0, data look quantized (uvf < uf_min), and t[l] <= R
#   No Diff       otherwise

# Euclid's algorithm on two positive numbers.
gcd2 <- function(a, b) {
  while (b != 0) {
    r <- a %% b
    a <- b
    b <- r
  }
  a
}

# Estimate bucket size R and unique-value fraction (uvf) from both classes' timings.
# R is the GCD of the gaps between consecutive distinct values. It is NA when the
# timings are not whole numbers (no estimate, so no relabeling).
resolution_info <- function(x, y) {
  z <- c(x, y)
  v <- sort(unique(z))
  uvf <- length(v) / length(z)
  R <- NA_real_
  if (length(v) >= 2 && all(v == round(v))) {
    d <- diff(v)
    g <- d[1]
    for (k in seq_along(d)) {
      g <- gcd2(g, d[k])
      if (g == 1) break   # cannot get smaller; native-resolution data exits almost at once
    }
    R <- g
  }
  list(R = R, uvf = uvf)
}

# Label each decile. use_uvf / use_r exist only so the ablations can switch a part off.
label_deciles <- function(dec, t, R, uvf, uf_min = 0.5, use_uvf = TRUE, use_r = TRUE) {
  lab <- ifelse(dec > 0, "Diff", "No Diff")
  if (is.na(R)) return(lab)
  quantized <- if (use_uvf) uvf < uf_min else TRUE
  if (quantized) {
    small <- if (use_r) t <= R else rep(TRUE, length(t))
    lab[dec == 0 & small] <- "Inconclusive"
  }
  lab
}

# post-A3 (2026-11-03): v2 labeler. A decile is Inconclusive only if it is not flagged
# and its decision threshold qmax is within k ticks of the resolution R (k = 1 by default).
label_deciles_v2 <- function(dec, qmax, R, k = 1) {
  lab <- ifelse(dec > 0, "Diff", "No Diff")
  if (is.na(R)) return(lab)
  lab[dec == 0 & qmax <= k * R] <- "Inconclusive"
  lab
}
