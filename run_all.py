"""One-click reproducible pipeline for the ProgFeed study & supplementary ETL benchmark.

Captures complete timestamped execution logs into results/pipeline_run.log and
structured aggregate outputs into results/progfeed_summary.json (tracked on GitHub;
zero raw student rows or PII).

Usage:
    python run_all.py                # full pipeline + local preview PDF & pitch deck
    python run_all.py --skip-pdf     # skip Chromium/Edge preview PDF rendering (e.g. Docker)
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RAW_PROGFEED = ROOT / "data" / "raw" / "progfeed" / "all_submissions_consolidated.csv"
LOG_PATH = ROOT / "results" / "pipeline_run.log"
SUMMARY_JSON = ROOT / "results" / "progfeed_summary.json"


def run_step(label: str, script: str, log_lines: list[str]) -> float:
    header = f"\n{'=' * 72}\n[STEP] {label} -> {script}\n{'=' * 72}"
    print(header, flush=True)
    log_lines.append(header)
    t0 = time.perf_counter()
    res = subprocess.run(
        [sys.executable, str(ROOT / script)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if res.stdout:
        print(res.stdout, end="", flush=True)
        log_lines.append(res.stdout.rstrip())
    if res.stderr:
        print(res.stderr, end="", file=sys.stderr, flush=True)
        log_lines.append("[STDERR]\n" + res.stderr.rstrip())
    elapsed = time.perf_counter() - t0
    if res.returncode != 0:
        msg = f"[FAIL] {script} exited with code {res.returncode} after {elapsed:.2f}s"
        log_lines.append(msg)
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        LOG_PATH.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
        raise SystemExit(msg)
    ok_msg = f"[OK] {label} finished in {elapsed:.2f}s"
    print(ok_msg, flush=True)
    log_lines.append(ok_msg)
    return round(elapsed, 3)


def verify_and_export_summary(step_timings: dict[str, float], log_lines: list[str]) -> None:
    """Verify CSV outputs match Tables II & III and write results/progfeed_summary.json."""
    import pandas as pd

    summary = pd.read_csv(ROOT / "data/processed/student_outcomes_summary.csv").set_index("feedback_type")
    contrasts = pd.read_csv(ROOT / "data/processed/progfeed_pairwise_contrasts.csv")
    regs = pd.read_csv(ROOT / "data/processed/progfeed_regression_results.csv")
    meta = json.loads((ROOT / "data/processed/progfeed_analysis_metadata.json").read_text(encoding="utf-8"))
    bench = pd.read_csv(ROOT / "data/processed/metrics_summary.csv")

    assert int(summary["student_lab_units"].sum()) == 803, "Expected 803 randomized student-lab units"
    assert int(summary["first_attempt_failed"].sum()) == 280, "Expected 280 initially failing units"
    assert round(float(summary.loc["nl", "mean_score_gain_pp_after_first_failure"]), 2) == 68.51
    assert round(float(summary.loc["no_feedback", "mean_score_gain_pp_after_first_failure"]), 2) == 64.55
    assert round(float(summary.loc["tc", "mean_score_gain_pp_after_first_failure"]), 2) == 63.19

    att_nlnone = contrasts[
        (contrasts["outcome"] == "attempts_to_full_pass")
        & (contrasts["arm_a"] == "nl")
        & (contrasts["arm_b"] == "no_feedback")
    ].iloc[0]
    att_nltc = contrasts[
        (contrasts["outcome"] == "attempts_to_full_pass")
        & (contrasts["arm_a"] == "nl")
        & (contrasts["arm_b"] == "tc")
    ].iloc[0]
    assert round(float(att_nlnone["diff_a_minus_b"]), 2) == -0.49
    assert float(att_nlnone["p_boot_holm"]) > 0.05  # Primary attempts contrast non-sig after Holm
    assert round(float(att_nltc["diff_a_minus_b"]), 2) == -0.72
    assert float(att_nltc["p_boot_holm"]) < 0.05    # Secondary nl vs tc contrast sig after Holm

    m3_nl = regs[
        (regs["model"] == "M3_ANCOVA_lab_FE_first_score_ITT")
        & (regs["term"].str.contains(r"\[T\.nl\]"))
    ].iloc[0]
    assert round(float(m3_nl["beta"]), 2) == -0.75
    assert round(float(m3_nl["r2"]), 3) == 0.654

    sha256_actual = hashlib.sha256(RAW_PROGFEED.read_bytes()).hexdigest()
    max_load = int(bench["load_level"].max())
    alt_full = bench[(bench["load_level"] == max_load) & (bench["variant"].str.contains("pandas"))].iloc[0]

    payload = {
        "generated_utc": datetime.now(timezone.utc).isoformat(),
        "dataset_sha256": sha256_actual,
        "randomization_audit": meta,
        "headline_findings": {
            "primary_raw_gain_nl_vs_none_pp": round(float(
                contrasts[(contrasts["outcome"] == "score_gain_pp") & (contrasts["analysis_set"].str.startswith("ITT")) & (contrasts["arm_a"] == "nl") & (contrasts["arm_b"] == "no_feedback")].iloc[0]["diff_a_minus_b"]
            ), 3),
            "primary_ancova_nl_vs_none_pp": round(float(m3_nl["beta"]), 3),
            "primary_ancova_nl_vs_none_p": round(float(m3_nl["p_value"]), 4),
            "primary_ancova_r2": round(float(m3_nl["r2"]), 4),
            "primary_attempts_nl_vs_none": {
                "diff": round(float(att_nlnone["diff_a_minus_b"]), 3),
                "ci95": [round(float(att_nlnone["ci95_low"]), 3), round(float(att_nlnone["ci95_high"]), 3)],
                "p_raw": round(float(att_nlnone["p_boot_two_sided"]), 4),
                "p_holm": round(float(att_nlnone["p_boot_holm"]), 4),
                "significant_after_holm": False,
            },
            "secondary_attempts_nl_vs_tc": {
                "diff": round(float(att_nltc["diff_a_minus_b"]), 3),
                "ci95": [round(float(att_nltc["ci95_low"]), 3), round(float(att_nltc["ci95_high"]), 3)],
                "p_raw": round(float(att_nltc["p_boot_two_sided"]), 4),
                "p_holm": round(float(att_nltc["p_boot_holm"]), 4),
                "hedges_g": round(float(att_nltc["hedges_g"]), 3),
                "significant_after_holm": True,
            },
        },
        "supplementary_etl_full_scale": {
            "input_rows": max_load,
            "pandas_median_ms": round(float(alt_full["median"]), 3),
            "speedup_vs_baseline": round(float(alt_full["speedup_vs_baseline"]), 3),
            "speedup_ci95": [round(float(alt_full["speedup_ci95_low"]), 3), round(float(alt_full["speedup_ci95_high"]), 3)],
        },
        "step_timings_seconds": step_timings,
        "runtime_environment": {
            "os": f"{platform.system()}-{platform.release()}",
            "python_version": platform.python_version(),
        },
    }
    SUMMARY_JSON.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    msg = "[VERIFIED] All headline metrics match Tables II & III; saved results/progfeed_summary.json."
    print("\n" + msg, flush=True)
    log_lines.append("\n" + msg)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--skip-pdf", action="store_true", help="Skip 4-slide pitch deck build")
    parser.add_argument("--rebuild-preview", action="store_true", help="Overwrite Task4_IEEE_Paper.pdf with local HTML->PDF preview")
    parser.add_argument("--skip-benchmark", action="store_true", help="Skip supplementary ETL benchmark")
    args = parser.parse_args()

    t_start = time.perf_counter()
    log_lines = [
        f"ProgFeed Reanalysis Pipeline Run — UTC {datetime.now(timezone.utc).isoformat()}",
        f"Python {platform.python_version()} | OS {platform.system()}-{platform.release()}",
    ]
    timings: dict[str, float] = {}

    if not RAW_PROGFEED.exists():
        timings["fetch_data"] = run_step("1/6 Download & SHA-256 verify ProgFeed dataset", "src/fetch_data.py", log_lines)
    else:
        msg = f"[SKIP] Raw ProgFeed dataset already present: {RAW_PROGFEED.relative_to(ROOT)}"
        print(msg, flush=True)
        log_lines.append(msg)

    timings["analyze_progfeed"] = run_step("2/6 Run ProgFeed statistical analysis & ANCOVA inference", "src/analyze_progfeed.py", log_lines)
    timings["visualize_progfeed"] = run_step("3/6 Export clean IEEE ProgFeed figures (Fig. 2 & Fig. 3)", "src/visualize_progfeed.py", log_lines)

    if not args.skip_benchmark:
        timings["benchmark"] = run_step("4/6 Run supplementary local ETL benchmark (100..17,385 rows)", "src/benchmark.py", log_lines)
        timings["process_data"] = run_step("5/6 Aggregate benchmark timings & speedup 95% CIs", "src/process_data.py", log_lines)
        timings["visualize_etl"] = run_step("6/6 Export log-scale ETL benchmark figures", "src/visualize.py", log_lines)

    verify_and_export_summary(timings, log_lines)

    if not args.skip_pdf:
        if args.rebuild_preview or not (ROOT / "output/pdf/Task4_IEEE_Paper.pdf").exists():
            timings["build_task4_preview_pdf"] = run_step("Build local HTML->PDF preview of IEEE paper", "src/build_task4_pdf.py", log_lines)
        else:
            msg = "[KEEP] Preserving Overleaf-compiled LaTeX PDF: output/pdf/Task4_IEEE_Paper.pdf (pass --rebuild-preview to overwrite)"
            print(msg, flush=True)
            log_lines.append(msg)
        timings["build_pitch_deck"] = run_step("Build 4-slide 5-Minute Pitch Deck PDF", "src/build_pitch_deck.py", log_lines)

    total_msg = f"\nALL STEPS COMPLETED SUCCESSFULLY in {time.perf_counter() - t_start:.2f}s."
    print(total_msg, flush=True)
    log_lines.append(total_msg)

    LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
    LOG_PATH.write_text("\n".join(log_lines) + "\n", encoding="utf-8")
    print(f"Saved full execution log -> {LOG_PATH.relative_to(ROOT)}", flush=True)


if __name__ == "__main__":
    main()
