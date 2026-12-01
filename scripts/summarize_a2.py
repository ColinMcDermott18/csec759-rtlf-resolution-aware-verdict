#!/usr/bin/env python3
"""
Build derived/a2_case_summary.csv: one row per A2 discrete-data case.

Inputs:
  derived/a2_discrete_data_deciles.csv  (from scripts/reextract_a2.sh)
  raw/a2_discrete_data/<case>/          (input CSV + RTLF .result file)

RTLF decision rule (RTLF_alpha_0_9.R, autotest()):
  a decile is flagged iff observed_diff > threshold  (strict >)
  threshold = max(noise_baseline, noise_modified), each the 99.9th percentile
  of same-class bootstrap gaps (B = 10,000). Overall alpha <= 0.9% (9 deciles x 0.1%).
"""
import pandas as pd
from pathlib import Path

REPO = Path.home() / "Artifacts-With-Great-Power-Come-Great-Side-Channels"
FILENAME = "Invalid_TLS_version_in_PMSvsCorrectly_formatted_PKCS#1_PMS_message.csv"
RAW = REPO / "raw" / "a2_discrete_data"
DECILES_CSV = REPO / "derived" / "a2_discrete_data_deciles.csv"
OUT_CSV = REPO / "derived" / "a2_case_summary.csv"

# (case, role, bin_width_ns, seed) -- ordered by increasing bin width
CASES = [
    ("control",              "matched control",     0,      None),
    ("control_run2",         "matched control (repeat)", 0, None),
    ("control_run3",         "matched control (repeat)", 0, None),
    ("sweep_1000ns_seed1",   "boundary sweep",      1000,   1),
    ("sweep_2000ns_seed1",   "boundary sweep",      2000,   1),
    ("sweep_5000ns_seed1",   "boundary sweep",      5000,   1),
    ("variant_10us_seed1",   "additional variant",  10000,  1),
    ("sweep_25000ns_seed1",  "boundary sweep",      25000,  1),
    ("primary_100us_seed1",  "primary failed case", 100000, 1),
    ("primary_100us_seed2",  "primary robustness",  100000, 2),
    ("primary_100us_seed3",  "primary robustness",  100000, 3),
    ("sweep_500000ns_seed1", "boundary sweep",      500000, 1),
]

EXIT_CODE_VERDICT = {"11": "Diff", "10": "No Diff"}


def main():
    deciles = pd.read_csv(DECILES_CSV)

    required = {"case", "decile", "flag", "observed_diff_ns", "threshold_ns", "verdict"}
    missing = required - set(deciles.columns)
    if missing:
        raise SystemExit(f"{DECILES_CSV} is missing columns {missing}; "
                         f"rerun scripts/reextract_a2.sh first.")

    rows = []
    problems = []

    for case, role, bw, seed in CASES:
        d = deciles[deciles["case"] == case]
        if len(d) != 9:
            problems.append(f"{case}: expected 9 decile rows, found {len(d)}")
            continue
        d10 = d[d["decile"] == 10].iloc[0]

        result_file = RAW / case / f"{FILENAME}.result-rtlf-alpha-0-9"
        exit_code = result_file.read_text().strip()

        n_rows_and_unique = pd.read_csv(RAW / case / FILENAME).iloc[:, 1]
        n_rows = len(n_rows_and_unique)
        unique_values = n_rows_and_unique.nunique()

        verdict = d10["verdict"]
        observed = d10["observed_diff_ns"]
        threshold = d10["threshold_ns"]

        # Consistency checks between the two independent outputs RTLF produced
        if EXIT_CODE_VERDICT.get(exit_code) != verdict:
            problems.append(f"{case}: exit code {exit_code} disagrees with RDATA verdict {verdict}")
        if int(d10["flag"]) != int(observed > threshold):
            problems.append(f"{case}: decile-10 flag does not match observed > threshold")

        rows.append({
            "case": case,
            "role": role,
            "bin_width_ns": bw if bw else "native",
            "seed": seed if seed is not None else "-",
            "rows": n_rows,
            "unique_values": unique_values,
            "unique_fraction": round(unique_values / n_rows, 4),
            "deciles_flagged": int(d["flag"].sum()),
            "d10_flag": int(d10["flag"]),
            "d10_observed_ns": observed,
            "d10_threshold_ns": threshold,
            "d10_margin_ns": observed - threshold,
            "exit_code": exit_code,
            "verdict": verdict,
            "expected": "Diff",
            "expected_basis": "native-resolution control is Diff; coarsening applies the same deterministic floor to both classes (Q2)",
            "budget": "B=10000 bootstrap, n=500000/class, 4 threads",
            "interpretation": ("correct detection" if verdict == "Diff"
                               else "false negative: decile-10 gap quantized to 0 bins" if observed == 0
                               else "false negative"),
            "raw_path": f"raw/a2_discrete_data/{case}/",
        })

    out = pd.DataFrame(rows)
    out.to_csv(OUT_CSV, index=False)

    pd.set_option("display.width", 250)
    print(out.drop(columns=["raw_path"]).to_string(index=False))
    print(f"\nWrote {OUT_CSV}")

    if problems:
        print("\nCONSISTENCY PROBLEMS:")
        for p in problems:
            print(f"  - {p}")
    else:
        print("All consistency checks passed (exit codes match verdicts; flags match observed > threshold).")


if __name__ == "__main__":
    main()
