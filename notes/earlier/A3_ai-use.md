AI USE DISCLOSURE - A3

Claude (the Claude app / Claude Code; the session model was shown as Sonnet 5.5) was used for assistance with this assignment. Everything below was checked by me against my own runs.

# How it was used

- Design discussion: talking through how to detect a coarse timer from the data, the GCD-of-gaps estimate of R, the unique-value fraction (uvf) gate, and the null-case and ablation designs.
- Code drafting: first drafts of tools/analyzer/r-files/resolution_check.R, the changes marked "# A3" in RTLF_alpha_0_9_res.R and readRData_res.R, the tool-code-1e branch in analyzeRealMeasurements.py, tests/test_resolution_check.R, and the scripts run_a3_one.sh, run_a3_pilot.sh, summarize_a3_*.R, replay_ablation*.R, make_null_case.py. I ran every script myself on my own machine and edited the ones that did not behave as intended.
- Report: help with outlining, wording, LaTeX tables, trimming to the page limit, and spelling/grammar checks. I chose the claims and the numbers; the numbers come from my derived/ files.
- Packaging: help with the folder layout, shell commands to assemble the ZIP, and drafts of README.md and the notes files, which I edited.
- No raw data in raw/ was generated or edited by the AI. All predictions in notes/10-13-2026_prediction.md were written by me before the runs they refer to.

# How AI output was verified

- tests/test_resolution_check.R passes; it exercises R recovery, the NA case for non-integer timings, and each branch of the decision rule.
- Replay self-checks (scripts/replay_ablation.R and replay_ablation_null.R) print TRUE for: full replay equals the stored labels, full_sN and off_sN share qmax, off replay equals the stored off labels.
- The prototype in mode "off" reproduces the baseline verdicts on every case (derived/a3_ablation_replay.csv).
- Numbers in the report were compared with derived/a3_*.csv and raw/*/*/run.meta.
- Cost claim (check time versus run time) was measured: resolution_info about 0.4 s and 1000 x label_deciles about 0.009 s on 1M values per class, against runs of 700 to 2300 s.

# AI suggestions that were incorrect and corrected

- A suggestion that my null-case prediction (250,000 rows per class) conflicted with a 500,000-row null case was wrong; the prediction already said 250,000 per class.
- A suggested comparison of R against the RTLF threshold was the wrong comparison for the rule; the rule compares the observed gap t with R.
- A draft of the "technical decision" answer reused an A1 decision; I replaced it with the seed decision, and the record is marked as reconstructed because I had not logged it.
- A file count that looked inconsistent came from an unescaped "." in a grep pattern; recounting with an exact match gave the correct number.
