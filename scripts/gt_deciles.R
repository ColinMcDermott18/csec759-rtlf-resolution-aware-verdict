source("tools/analyzer/r-files/resolution_check.R")
p <- seq(0.1, 0.9, by = 0.1)
for (f in commandArgs(trailingOnly = TRUE)) {
  d <- read.csv(f)
  x <- d$V2[d$V1 == "BASELINE"]
  y <- d$V2[d$V1 == "MODIFIED"]
  r <- resolution_info(x, y)
  t <- abs(quantile(x, p, type = 2) - quantile(y, p, type = 2))
  cat(basename(f), "| R:", r$R, "| uvf:", round(r$uvf, 4), "| IQR:", IQR(c(x, y)),
      "| t<=R:", sum(t <= r$R), "of 9\n  t:", paste(t, collapse = " "), "\n")
}
