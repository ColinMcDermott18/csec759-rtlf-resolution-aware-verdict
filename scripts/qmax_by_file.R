for (f in commandArgs(trailingOnly = TRUE)) {
  e <- new.env(); nm <- load(f, e); o <- get(nm[1], e)
  p <- strsplit(f, "/")[[1]]; case <- p[length(p) - 2]
  cat(sprintf("%-36s R=%g uvf=%.4f  deciles with qmax<=R: %d | qmax: %s\n",
              case, o[[7]], o[[8]], sum(o[[3]] <= o[[7]]), paste(o[[3]], collapse = " ")))
}
