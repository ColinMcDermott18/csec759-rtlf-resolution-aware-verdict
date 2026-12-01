for (f in commandArgs(trailingOnly = TRUE)) {
  e <- new.env(); nm <- load(f, e); o <- get(nm[1], e)
  cat("=====", f, "\n")
  cat("dec    :", o[[1]], "\n")
  cat("t      :", o[[2]], "\n")
  cat("elem3  :", o[[3]], "\n")
  cat("elem4  :", o[[4]], "\n")
  cat("elem5  :", o[[5]], "\n")
  cat("labels :", o[[6]], "\n")
  cat("R      :", o[[7]], " uvf:", o[[8]], "\n")
}
