#!/usr/bin/env Rscript
# Extract RTLF output from a .RDATA file into CSV rows.
# output = list(dec, t, qmax, maxq1, maxq2) per RTLF_alpha_0_9.R autotest()
args <- commandArgs(trailingOnly = TRUE)
load(args[1], loaded <- new.env())
caseLabel <- args[2]
out <- loaded[["output"]]

flags <- out[[1]]  # 1 if t > qmax
t     <- out[[2]]  # observed |q_BASELINE - q_MODIFIED| per decile (ns)
qmax  <- out[[3]]  # detection threshold = max(maxq1, maxq2) (ns)
mq1   <- out[[4]]  # 99.9th pct of BASELINE-vs-BASELINE bootstrap gaps (ns)
mq2   <- out[[5]]  # 99.9th pct of MODIFIED-vs-MODIFIED bootstrap gaps (ns)
verdict <- ifelse(max(flags) > 0, "Diff", "No Diff")

for (i in seq_along(flags)) {
  cat(caseLabel, i * 10, flags[i], t[i], qmax[i], mq1[i], mq2[i], verdict, sep = ",")
  cat("\n")
}
