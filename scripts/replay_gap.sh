#!/bin/bash
# Defense replay: recompute RTLF's observed decile-10 gap (t) from raw case CSVs. No bootstrap; ~seconds.
REPO=~/Artifacts-With-Great-Power-Come-Great-Side-Channels
for c in control sweep_5000ns_seed1 variant_10us_seed1 primary_100us_seed1; do
  docker run --rm -e CASE="$c" -v "$REPO/raw/a2_discrete_data/$c":/data \
    --entrypoint Rscript timing-analyzer-real -e '
      d <- read.csv(list.files("/data", pattern="\\.csv$", full.names=TRUE)[1])
      d$V1 <- trimws(d$V1)
      q <- function(v) quantile(v, 0.1, type=2, names=FALSE)
      t <- abs(q(d$V2[d$V1=="BASELINE"]) - q(d$V2[d$V1=="MODIFIED"]))
      cat(sprintf("%-22s decile-10 observed gap = %g ns\n", Sys.getenv("CASE"), t))'
done
