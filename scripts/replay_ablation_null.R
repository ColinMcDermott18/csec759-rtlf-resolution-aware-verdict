# Usage (repo root): Rscript scripts/replay_ablation_null.R
# Re-labels saved Assignment 3 null results (raw/a3_null) under four modes. Base R only. No bootstrap is rerun.
source("tools/analyzer/r-files/resolution_check.R")
uf_min <- 0.5
verdict <- function(lab) if (any(lab == "Diff")) 11 else if (any(lab == "Inconclusive")) 12 else 10
relabel <- function(mode, dec, t, R, uvf) {
  switch(mode,
    full   = label_deciles(dec, t, R, uvf, uf_min),
    no_uvf = label_deciles(dec, t, R, uvf, uf_min, use_uvf = FALSE),
    no_r   = label_deciles(dec, t, R, uvf, uf_min, use_r = FALSE),
    off    = label_deciles(dec, t, NA_real_, uvf, uf_min))
}
load_out <- function(d) {
  rd <- list.files(d, pattern = "\\.RDATA$", full.names = TRUE)
  e <- new.env(); load(rd[1], e); e$output
}
rows <- list()
for (d in sort(Sys.glob("raw/a3_null/*/full_s*"))) {
  case <- basename(dirname(d)); run <- sub("full_s", "", basename(d))
  o <- load_out(d); dec <- o[[1]]; t <- o[[2]]; R <- o[[7]]; uvf <- o[[8]]
  od <- sub("full_s", "off_s", d, fixed = TRUE)
  eo <- if (dir.exists(od)) load_out(od) else NULL
  full_ok <- identical(relabel("full", dec, t, R, uvf), o[[6]])
  same_boot <- if (!is.null(eo)) identical(o[[3]], eo[[3]]) else NA
  off_ok <- if (!is.null(eo)) identical(relabel("off", dec, t, R, uvf), eo[[6]]) else NA
  for (mode in c("full", "no_uvf", "no_r", "off")) {
    lab <- relabel(mode, dec, t, R, uvf)
    rows[[length(rows) + 1]] <- data.frame(case = case, run = run, mode = mode,
      n_diff = sum(lab == "Diff"), n_inconclusive = sum(lab == "Inconclusive"),
      n_nodiff = sum(lab == "No Diff"), exit_code = verdict(lab),
      full_matches_stored = full_ok, same_qmax_as_off_run = same_boot, off_matches_stored = off_ok,
      stringsAsFactors = FALSE)
  }
}
r <- do.call(rbind, rows)
write.csv(r, "derived/a3_null_ablation_replay.csv", row.names = FALSE)
cat("Self-checks over", length(unique(paste(r$case, r$run))), "runs:\n")
cat("  full replay == stored labels:", all(r$full_matches_stored), "\n")
cat("  full_sN and off_sN share qmax:", all(r$same_qmax_as_off_run), "\n")
cat("  off replay == stored off labels:", all(r$off_matches_stored), "\n\n")
agg <- aggregate(cbind(n_diff, n_inconclusive, n_nodiff) ~ case + mode, data = r,
                 FUN = function(x) paste(sort(unique(x)), collapse = "/"))
codes <- aggregate(exit_code ~ case + mode, data = r, FUN = function(x) paste(sort(unique(x)), collapse = "/"))
out <- merge(agg, codes); print(out[order(out$case, out$mode), ], row.names = FALSE)
