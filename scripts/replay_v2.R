source("tools/analyzer/r-files/resolution_check.R")
verdict <- function(lab) if (any(lab == "Diff")) 11 else if (any(lab == "Inconclusive")) 12 else 10
v2 <- function(dec, qmax, R, k) {
  lab <- ifelse(dec > 0, "Diff", "No Diff")
  if (!is.na(R)) lab[dec == 0 & qmax <= k * R] <- "Inconclusive"
  lab
}
files <- unlist(lapply(commandArgs(trailingOnly = TRUE), function(r)
  list.files(r, pattern = "RDATA$", recursive = TRUE, full.names = TRUE)))
files <- files[grepl("/full_s[0-9]+/", files)]
rows <- lapply(files, function(f) {
  e <- new.env(); nm <- load(f, e); o <- get(nm[1], e)
  if (length(o) < 8) return(NULL)
  dec <- o[[1]]; t <- o[[2]]; qmax <- o[[3]]; R <- o[[7]]; uvf <- o[[8]]
  p <- strsplit(f, "/")[[1]]; n <- length(p)
  data.frame(case = p[n - 2], run = p[n - 1], R = R, uvf = round(uvf, 4),
    v1_matches_stored = all(label_deciles(dec, t, R, uvf) == o[[6]]),
    v1 = verdict(o[[6]]),
    v2_k1 = verdict(v2(dec, qmax, R, 1)),
    v2_k2 = verdict(v2(dec, qmax, R, 2)),
    v2_k4 = verdict(v2(dec, qmax, R, 4)),
    inc_v1 = sum(o[[6]] == "Inconclusive"),
    inc_v2_k1 = sum(v2(dec, qmax, R, 1) == "Inconclusive"),
    min_qmax_over_R = if (is.na(R)) NA else round(min(qmax / R), 2))
})
res <- do.call(rbind, rows)
print(res, row.names = FALSE)
write.csv(res, "raw/a3_post_gt/v2_replay.csv", row.names = FALSE)
cat("\nv1 reproduces stored labels in all runs:", all(res$v1_matches_stored), "\n")
