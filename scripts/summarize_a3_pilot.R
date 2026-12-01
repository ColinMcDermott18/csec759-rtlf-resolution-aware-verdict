# Usage (repo root): Rscript scripts/summarize_a3_pilot.R
# Reads raw/a3_pilot/*/*/run.meta and each run's .RDATA; writes derived/a3_pilot_runs.csv and derived/a3_pilot_deciles.csv
meta_val <- function(lines, key) {
  l <- grep(paste0("^", key, ": "), lines, value = TRUE)
  if (length(l)) sub(paste0("^", key, ": "), "", l[1]) else NA_character_
}
runs <- Sys.glob("raw/a3_pilot/*/*/run.meta")
srows <- list(); drows <- list()
for (m in runs) {
  d <- dirname(m); lines <- readLines(m)
  rd <- list.files(d, pattern = "\\.RDATA$", full.names = TRUE)
  case <- meta_val(lines, "case"); conf <- meta_val(lines, "config"); run <- meta_val(lines, "run_index_or_seed")
  if (length(rd) == 0) {
    srows[[length(srows) + 1]] <- data.frame(case = case, config = conf, run = run,
      result_code = meta_val(lines, "result_code"), elapsed_s = as.numeric(meta_val(lines, "elapsed_s")),
      n_flagged = NA, R = NA, uvf = NA, n_inconclusive = NA, stringsAsFactors = FALSE)
    next
  }
  e <- new.env(); load(rd[1], e); o <- e$output
  proto <- length(o) >= 8
  lab <- if (proto) o[[6]] else rep(NA_character_, 9)
  srows[[length(srows) + 1]] <- data.frame(case = case, config = conf, run = run,
    result_code = meta_val(lines, "result_code"), elapsed_s = as.numeric(meta_val(lines, "elapsed_s")),
    n_flagged = sum(o[[1]] > 0), R = if (proto) o[[7]] else NA, uvf = if (proto) o[[8]] else NA,
    n_inconclusive = if (proto) sum(lab == "Inconclusive") else NA, stringsAsFactors = FALSE)
  drows[[length(drows) + 1]] <- data.frame(case = case, config = conf, run = run, decile = 1:9,
    dec = o[[1]], t = o[[2]], qmax = o[[3]], label = lab, stringsAsFactors = FALSE)
}
s <- do.call(rbind, srows); dd <- do.call(rbind, drows)
s <- s[order(s$case, s$config, s$run), ]; dd <- dd[order(dd$case, dd$config, dd$run, dd$decile), ]
write.csv(s, "derived/a3_pilot_runs.csv", row.names = FALSE)
write.csv(dd, "derived/a3_pilot_deciles.csv", row.names = FALSE)
print(s, row.names = FALSE)
cat("\nRuns:", nrow(s), "\n")
