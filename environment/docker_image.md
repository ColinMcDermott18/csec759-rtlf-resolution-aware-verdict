# Docker image `timing-analyzer-real`

The runs use the Docker image `timing-analyzer-real`, built from the analyzer in the upstream
artifact. Upstream: `RUB-NDS/Artifacts-With-Great-Power-Come-Great-Side-Channels`, commit
`e1cb08804029775cc0f19a2ace2fd2d65d8a8eff` (also in `notes/repo_commit_hash.txt`). The upstream
Dockerfiles are in `environment/dockerfiles/`. Inside the image: R 4.3.1, Python 3.11.14 (see
`environment/versions.txt`).

Image ID: `sha256:2b81f6f93bc98de880438bdf8494fd4c7300b049ca1f7e105e29bf40d77b635f`. Every
`run.meta` under `raw/` records this ID (2,041 entries, one value), and `docker image ls` showed
`2b81f6f93bc9` on 2026-12-01.

Build, as given in my Assignment 3 README:
`cd tools && docker build -t timing-analyzer-real -f dockerfile-analyzer-real .` (that Dockerfile
is `environment/dockerfiles/dockerfile-analyzer-real`). The one change described next was then
made in a running container and committed over the same tag.

## One change to the baseline script inside the image

On this base image the upstream build leaves tidyverse unusable. `install.packages('tidyverse')`
fails to compile three sub-packages (systemfonts, fs, arrow) and R does not return a nonzero exit
code, so the build "succeeds" but every analysis exits with code 1. I found this in Assignment 1
(`notes/earlier/A1_Debugging_Log.txt`, issue 1).

The commands, as given in my Assignment 1 README:

```
docker run --rm -it --entrypoint /bin/sh timing-analyzer-real
# inside the container:
sed -i 's/library(tidyverse)/library(dplyr)/' /analyzer/r-files/t-test.R
sed -i 's/library(tidyverse)/library(dplyr)/' /analyzer/r-files/RTLF_alpha_0_9.R
exit
# from a second terminal, while the container is still running:
docker ps                      # find the container ID
docker commit <container_id> timing-analyzer-real
```

That is, the fix was to replace `library(tidyverse)` with `library(dplyr)` in the image's copies of
`/analyzer/r-files/t-test.R` and `/analyzer/r-files/RTLF_alpha_0_9.R` (the scripts use only a few
dplyr functions), then `docker commit`. The baseline runs therefore use the original RTLF script
with that one change. `patches/baseline_image_vs_upstream.diff` shows the exact difference
between the image's copy and the upstream file (a one-line change). `environment/image_RTLF_alpha_0_9.R`
is a copy of the image's script and `environment/rtlf_patch_vs_artifact.diff` is the same one-line
change in plain `diff` format.

## How v1 and v2 runs differ

`scripts/run_a3_one.sh` mounts `tools/analyzer/r-files` and
`tools/analyzer/scripts/analyzeRealMeasurements.py` read-only over the image's copies and runs
tool code `1e` with `RTLF_RES_MODE` and `RTLF_SEED`. Baseline runs use tool code `1b` with no
mounts, so they run the image's own script.

## Check that the image works

A run that exits with code 1 instead of 10 or 11 means the R script failed. Run the R script by
hand inside the container to see the error.
