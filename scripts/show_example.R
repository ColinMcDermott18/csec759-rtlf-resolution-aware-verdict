# Per-decile table for one stored result: observed gap, noise threshold, R, and the labels.
# Usage (repo root): Rscript scripts/show_example.R <full_s1 RDATA file>
source("tools/analyzer/r-files/resolution_check.R")
f <- commandArgs(trailingOnly = TRUE)[1]
e <- new.env(); nm <- load(f, e); o <- get(nm[1], e)
dec <- o[[1]]; t <- o[[2]]; qmax <- o[[3]]; R <- o[[7]]; uvf <- o[[8]]
d <- data.frame(decile = 1:9, gap = round(t, 1), threshold = round(qmax, 1),
                rtlf = ifelse(dec > 0, "Diff", "No Diff"),
                v1 = label_deciles(dec, t, R, uvf), v2 = label_deciles_v2(dec, qmax, R, 1))
cat(f, "\nR =", R, " uvf =", round(uvf, 5), "\n"); print(d, row.names = FALSE)
