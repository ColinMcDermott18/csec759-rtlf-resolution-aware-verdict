# AI use disclosure: final project

Tool: Claude (Anthropic), through the Claude app and Claude Code (the session model was shown as
Sonnet 5.5). Earlier disclosures for Assignments 1 to 3 are in `notes/earlier/`;
they still apply to the code from those assignments (for example `resolution_check.R`,
`run_a3_one.sh`, `replay_ablation*.R`, `make_null_case.py`, and the A2 scripts).

## How it was used in the final project

- Reviewing report drafts: checking claims against the Dunsche et al. paper, finding wrong
  cross-references, table numbers and typos, and checking numbers against the output I pasted.
- Drafting replacement text for parts of the report. I chose the claims and the numbers; the
  numbers come from `derived/` and the summary CSVs in `raw/`.
- Two read-only scripts, `scripts/ablation_gap_vs_threshold.R` and `scripts/show_example.R`, and a
  short read-only snippet that printed the gaps and thresholds of the p04 file (it is not saved as
  a file). They relabel or print stored results and run no bootstrap. I ran each one and read its
  output.
- Interpreting output I pasted into the session (run times, tallies, per-decile tables).
- Packaging: drafts of `README.md`, the notes files and the staging commands, which I edited.
- Code: all the scripts I wrote for the final project were written with AI assistance. That covers
  the v2 labelling code in `resolution_check.R` and `RTLF_alpha_0_9_res.R`, everything in
  `scripts/` that is not from the upstream artifact (for example `make_a3_cases.py`,
  `make_realsw_*.py`, `make_jitter_cases.py`, `run_a3_batch.sh`, `check_a3_batch.sh`,
  `summarize_*.py`, `summarize_jitter16.sh`, `ttest_cases.py`, `qmax_by_file.R`) and
  `tests/test_resolution_check_v2.R`. I ran them, and the report uses their outputs. The upstream
  artifact's own code in `tools/` is not mine or the AI's.
- No data in `raw/` was generated or edited by the AI. Claude ran no experiment.

## How the output was verified

- Report numbers were compared with `derived/*.csv`, the `summary_*.csv` files in `raw/`, and
  `run.meta` files.
- The cost table was recomputed by hand from the stored `run.meta` timings and matches the output
  of `scripts/summarize_timing.py`.
- `awk -F, 'FNR>1 && $6!=$7' derived/ablation_gap_vs_threshold_*.csv | wc -l` prints 0: v2 and
  v1-threshold give the same file verdict on every null file and step.
- The replay scripts relabel stored results without rerunning the bootstrap, so the labels are a
  pure function of the stored thresholds and gaps.
- The paper's claims (11 libraries, 823 versions, thresholds, Section 7.3 settings) were checked
  against the paper text.

## Suggestions that were wrong or imprecise, and what I did

- A draft assumed a native timer step of R = 1. The data give R = 2. Sections 3.2 and 4.1 were
  corrected.
- A draft said the real thresholds were "many steps wide". That was too general. The report now
  says that in every real leak run that ended in No Diff all nine thresholds were larger than R.
- A draft required a difference of "two steps or more" in Section 3.3. With half-step gaps that is
  imprecise. It now says the difference has to exceed one step.
- Claude flagged the paper's statement that the other tools each missed leaks that RTLF reported.
  The paper supports "each missed at least one leak", and the report uses that wording.
- A pilot path was given wrongly: the pilot native null is under `raw/a3_null`, not under
  `raw/a3_pilot`.
- Claude misread an empty tally for `raw/a3_jitter16` as an empty folder. The summarizer only
  looks for the `jit_` prefix; the folder holds 90 case folders.

## A suggestion I first rejected and later adopted

In Assignment 3 I rejected a suggestion to compare the RTLF noise threshold with R, and kept the
rule that compares the observed gap with R (v1). The final held-out null files showed that v1
falsely reports Inconclusive on 30 of 30 native nulls. v2 uses the threshold comparison, and a
focused check (`notes/decisions.md`, entry 1) shows that this comparison, not the other gate in
v1, removes those false verdicts.
