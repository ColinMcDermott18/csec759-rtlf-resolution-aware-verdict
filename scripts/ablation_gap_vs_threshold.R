# Focused mechanism check from stored results (no bootstrap rerun).
# v1: observed gap vs R with the uvf gate. v2: noise threshold vs R, no gate.
# v1thr: uvf gate kept, but the noise threshold is compared to R instead of the observed gap.
# Usage (repo root): Rscript scripts/ablation_gap_vs_threshold.R <full_s1 RDATA files> > out.csv
source("tools/analyzer/r-files/resolution_check.R")
verdict <- function(lab) if (any(lab == "Diff")) 11 else if (any(lab == "Inconclusive")) 12 else 10
cat("case,level,R,uvf,v1,v2,v1thr\n")
for (f in commandArgs(trailingOnly = TRUE)) {
  e <- new.env(); nm <- load(f, e); o <- get(nm[1], e)
  p <- strsplit(f, "/")[[1]]; case <- p[length(p) - 2]
  level <- sub(".*_L([0-9]+)$", "\\1", case)
  dec <- o[[1]]; t <- o[[2]]; qmax <- o[[3]]; R <- o[[7]]; uvf <- o[[8]]
  cat(sprintf("%s,%s,%g,%.5f,%d,%d,%d\n", case, level, R, uvf,
      verdict(label_deciles(dec, t, R, uvf)),
      verdict(label_deciles_v2(dec, qmax, R, 1)),
      verdict(label_deciles(dec, qmax, R, uvf))))
}
