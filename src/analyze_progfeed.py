"""Prepare student-by-lab outcomes and formal cluster-adjusted inference from ProgFeed.

The analysis is restricted to the four labs (lab05, lab06, lab07, lab09) whose
feedback arm was randomized at the student-lab level across three conditions:
no feedback (baseline control), generated failing test-case hint (tc), and
natural-language hint (nl).

Outputs written under data/processed/:
  - student_outcomes_summary.csv  : per-arm balance, delivery, attrition & outcomes
  - progfeed_pairwise_contrasts.csv: student-cluster bootstrap pairwise deltas,
                                     Holm-adjusted p-values, and Cohen's d / Hedges' g
  - progfeed_regression_results.csv: cluster-robust OLS regressions controlling for
                                     lab fixed effects and baseline first-attempt score
  - progfeed_balance_by_lab.csv   : per-lab randomization balance check
  - progfeed_analysis_metadata.json: randomization audit & environment metadata
"""
from __future__ import annotations

import argparse
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "data/raw/progfeed/all_submissions_consolidated.csv"
DEFAULT_OUTPUT = ROOT / "data/processed/student_outcomes_summary.csv"
PROCESSED_DIR = ROOT / "data/processed"
RANDOMIZED_LABS = {"lab05", "lab06", "lab07", "lab09"}
ARMS = ("no_feedback", "tc", "nl")
CONTRASTS = (
    ("nl", "no_feedback", "primary"),
    ("tc", "no_feedback", "secondary"),
    ("nl", "tc", "secondary"),
)


def submission_outcomes(path: Path) -> pd.DataFrame:
    """Aggregate graded-test rows -> submissions -> student-lab trajectories."""
    data = pd.read_csv(path, keep_default_na=False)
    required = {
        "student_id", "lab", "submission_timestamp", "score", "max_score",
        "ai_feedback_type", "ai_feedback_text", "status", "consented",
    }
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"ProgFeed schema is missing columns: {sorted(missing)}")

    data = data[
        (data["consented"].astype(str).str.lower() == "true")
        & data["lab"].isin(RANDOMIZED_LABS)
    ].copy()
    data["score"] = pd.to_numeric(data["score"], errors="coerce")
    data["max_score"] = pd.to_numeric(data["max_score"], errors="coerce")

    keys = ["student_id", "lab", "submission_timestamp"]
    submissions = data.groupby(keys, as_index=False).agg(
        score=("score", "sum"),
        max_score=("max_score", "sum"),
        feedback_type=("ai_feedback_type", "first"),
        feedback_delivered=(
            "ai_feedback_text",
            lambda s: s.astype(str).str.strip().ne("").any(),
        ),
        failed_tests=(
            "status",
            lambda s: s.astype(str).str.lower().eq("failed").sum(),
        ),
        n_tests=("status", "size"),
    )
    submissions = submissions[submissions["max_score"] > 0].copy()
    submissions["score_pct"] = 100.0 * submissions["score"] / submissions["max_score"]
    submissions["ts_dt"] = pd.to_datetime(
        submissions["submission_timestamp"],
        format="%Y-%m-%d-%H-%M-%S",
        errors="coerce",
    )
    submissions = submissions.sort_values(keys).reset_index(drop=True)
    submissions["attempt"] = submissions.groupby(["student_id", "lab"]).cumcount() + 1

    # Verify arm assignment does not switch within a student-lab unit.
    arm_counts = submissions.groupby(["student_id", "lab"])["feedback_type"].nunique()
    if (arm_counts > 1).any():
        raise ValueError("Feedback assignment changes within a student-lab unit")

    units = submissions.groupby(["student_id", "lab"], as_index=False).agg(
        feedback_type=("feedback_type", "first"),
        attempts=("attempt", "max"),
        first_score_pct=("score_pct", "first"),
        final_score_pct=("score_pct", "last"),
        first_failed_tests=("failed_tests", "first"),
        feedback_delivered=("feedback_delivered", "max"),
        first_ts=("ts_dt", "first"),
        last_ts=("ts_dt", "last"),
    )

    full_pass = submissions.assign(full_pass=submissions["score_pct"] >= 99.999)
    first_pass = (
        full_pass[full_pass["full_pass"]]
        .sort_values(["student_id", "lab", "attempt"])
        .groupby(["student_id", "lab"], as_index=False)
        .agg(
            attempts_to_full_pass=("attempt", "first"),
            first_full_pass_ts=("ts_dt", "first"),
        )
    )
    units = units.merge(first_pass, on=["student_id", "lab"], how="left")
    units["first_attempt_failed"] = units["first_score_pct"] < 99.999
    units["eventual_full_pass"] = units["attempts_to_full_pass"].notna()
    units["retried"] = units["attempts"] > 1
    units["score_gain_pp"] = units["final_score_pct"] - units["first_score_pct"]

    # Hake normalized gain: (final - first) / (100 - first) for initially failing units
    headroom = 100.0 - units["first_score_pct"]
    units["normalized_gain"] = np.where(
        units["first_attempt_failed"] & (headroom > 1e-6),
        units["score_gain_pp"] / headroom,
        np.nan,
    )

    # Elapsed minutes from first submission to first full-credit submission
    delta_min = (units["first_full_pass_ts"] - units["first_ts"]).dt.total_seconds() / 60.0
    units["time_to_full_pass_min"] = np.where(
        units["first_attempt_failed"] & units["eventual_full_pass"],
        delta_min,
        np.nan,
    )
    return units


def cluster_bootstrap_ci(
    units: pd.DataFrame,
    value: str,
    seed: int = 42,
    n_resamples: int = 5000,
    stat_fn=np.mean,
) -> tuple[float, float]:
    """Percentile 95% CI from resampling students, retaining each student's labs."""
    clusters = {
        student: group[value].dropna().to_numpy(dtype=float)
        for student, group in units.groupby("student_id")
    }
    clusters = {s: v for s, v in clusters.items() if len(v)}
    if len(clusters) < 2:
        return float("nan"), float("nan")
    rng = np.random.default_rng(seed)
    student_ids = np.asarray(sorted(clusters))
    draws = np.empty(n_resamples, dtype=float)
    for i in range(n_resamples):
        sampled = rng.choice(student_ids, size=len(student_ids), replace=True)
        values = np.concatenate([clusters[s] for s in sampled])
        draws[i] = float(stat_fn(values))
    lo, hi = np.quantile(draws, [0.025, 0.975])
    return float(lo), float(hi)


def hedges_g(a: np.ndarray, b: np.ndarray) -> tuple[float, float]:
    """Return (Cohen's d, Hedges' g) for two independent samples a - b."""
    a = np.asarray(a, dtype=float)
    b = np.asarray(b, dtype=float)
    a = a[~np.isnan(a)]
    b = b[~np.isnan(b)]
    n1, n2 = len(a), len(b)
    if n1 < 2 or n2 < 2:
        return float("nan"), float("nan")
    s_pool = np.sqrt(
        ((n1 - 1) * np.var(a, ddof=1) + (n2 - 1) * np.var(b, ddof=1)) / (n1 + n2 - 2)
    )
    if s_pool <= 0:
        return float("nan"), float("nan")
    d = float((np.mean(a) - np.mean(b)) / s_pool)
    j = 1.0 - 3.0 / (4.0 * (n1 + n2) - 9.0)
    return d, float(d * j)


def cluster_bootstrap_contrast(
    df: pd.DataFrame,
    arm_a: str,
    arm_b: str,
    value: str,
    seed: int = 42,
    n_resamples: int = 5000,
) -> dict:
    """Student-cluster bootstrap for between-arm difference: mean(arm_a) - mean(arm_b).

    Resamples students across the combined two-arm pool so that students appearing
    in both arms across different labs retain their within-student pairing.
    """
    sub = df[df["feedback_type"].isin([arm_a, arm_b])].dropna(subset=[value]).copy()
    vals_a = sub.loc[sub["feedback_type"] == arm_a, value].to_numpy(dtype=float)
    vals_b = sub.loc[sub["feedback_type"] == arm_b, value].to_numpy(dtype=float)
    point_diff = float(np.mean(vals_a) - np.mean(vals_b))
    d_val, g_val = hedges_g(vals_a, vals_b)

    # Pre-index values per student for fast resampling
    clusters_a: dict[str, np.ndarray] = {}
    clusters_b: dict[str, np.ndarray] = {}
    all_students = sorted(sub["student_id"].unique())
    for sid, grp in sub.groupby("student_id"):
        va = grp.loc[grp["feedback_type"] == arm_a, value].to_numpy(dtype=float)
        vb = grp.loc[grp["feedback_type"] == arm_b, value].to_numpy(dtype=float)
        if len(va):
            clusters_a[sid] = va
        if len(vb):
            clusters_b[sid] = vb

    rng = np.random.default_rng(seed)
    student_arr = np.asarray(all_students)
    diffs = np.empty(n_resamples, dtype=float)
    valid_draws = 0
    for i in range(n_resamples):
        sampled = rng.choice(student_arr, size=len(student_arr), replace=True)
        sa = [clusters_a[s] for s in sampled if s in clusters_a]
        sb = [clusters_b[s] for s in sampled if s in clusters_b]
        if sa and sb:
            diffs[valid_draws] = float(np.concatenate(sa).mean() - np.concatenate(sb).mean())
            valid_draws += 1
    diffs = diffs[:valid_draws]
    ci_lo, ci_hi = np.quantile(diffs, [0.025, 0.975])
    se_boot = float(np.std(diffs, ddof=1))

    # Two-sided percentile bootstrap p-value (null: diff == 0)
    p_le = (np.sum(diffs <= 0.0) + 1.0) / (len(diffs) + 1.0)
    p_ge = (np.sum(diffs >= 0.0) + 1.0) / (len(diffs) + 1.0)
    p_two = float(min(1.0, 2.0 * min(p_le, p_ge)))

    # Cluster-robust OLS Wald test on the exact same two-arm subset
    sub["is_arm_a"] = (sub["feedback_type"] == arm_a).astype(float)
    ols_res = smf.ols(f"{value} ~ is_arm_a", data=sub).fit(
        cov_type="cluster", cov_kwds={"groups": sub["student_id"]}
    )
    p_wald = float(ols_res.pvalues["is_arm_a"])
    se_wald = float(ols_res.bse["is_arm_a"])

    return {
        "arm_a": arm_a,
        "arm_b": arm_b,
        "n_a": int(len(vals_a)),
        "n_b": int(len(vals_b)),
        "n_clusters": int(len(all_students)),
        "mean_a": float(np.mean(vals_a)),
        "mean_b": float(np.mean(vals_b)),
        "diff_a_minus_b": point_diff,
        "se_boot": se_boot,
        "ci95_low": float(ci_lo),
        "ci95_high": float(ci_hi),
        "p_boot_two_sided": p_two,
        "se_cluster_wald": se_wald,
        "p_cluster_wald": p_wald,
        "cohens_d": d_val,
        "hedges_g": g_val,
    }


def compute_pairwise_contrasts(
    units: pd.DataFrame, seed: int = 42, n_resamples: int = 5000
) -> pd.DataFrame:
    """Compute formal pairwise between-arm contrasts with Holm multiplicity control."""
    failed = units[units["first_attempt_failed"]].copy()
    per_protocol = failed[
        (failed["feedback_type"] == "no_feedback") | (failed["feedback_delivered"])
    ].copy()

    specs = [
        ("score_gain_pp", "ITT (all initially failing)", failed),
        ("normalized_gain", "ITT (all initially failing)", failed),
        ("attempts_to_full_pass", "ITT (reached full credit)", failed[failed["eventual_full_pass"]].copy()),
        ("score_gain_pp", "Per-protocol (feedback delivered)", per_protocol),
    ]

    all_rows = []
    for outcome, analysis_set, subset in specs:
        block = []
        for idx, (arm_a, arm_b, role) in enumerate(CONTRASTS):
            res = cluster_bootstrap_contrast(
                subset, arm_a, arm_b, outcome, seed=seed + idx, n_resamples=n_resamples
            )
            res["outcome"] = outcome
            res["analysis_set"] = analysis_set
            res["contrast_role"] = role
            block.append(res)

        # Holm-Bonferroni correction across the 3 pairwise contrasts per outcome/set
        _, p_adj_boot, _, _ = multipletests(
            [r["p_boot_two_sided"] for r in block], alpha=0.05, method="holm"
        )
        _, p_adj_wald, _, _ = multipletests(
            [r["p_cluster_wald"] for r in block], alpha=0.05, method="holm"
        )
        for r, pb, pw in zip(block, p_adj_boot, p_adj_wald):
            r["p_boot_holm"] = float(pb)
            r["p_wald_holm"] = float(pw)
        all_rows.extend(block)

    cols = [
        "outcome", "analysis_set", "contrast_role", "arm_a", "arm_b",
        "n_a", "n_b", "n_clusters", "mean_a", "mean_b", "diff_a_minus_b",
        "se_boot", "ci95_low", "ci95_high", "p_boot_two_sided", "p_boot_holm",
        "se_cluster_wald", "p_cluster_wald", "p_wald_holm", "cohens_d", "hedges_g",
    ]
    return pd.DataFrame(all_rows)[cols]


def fit_cluster_regressions(units: pd.DataFrame) -> pd.DataFrame:
    """Fit cluster-robust OLS models with lab fixed effects and baseline score control."""
    failed = units[units["first_attempt_failed"]].copy()
    per_protocol = failed[
        (failed["feedback_type"] == "no_feedback") | (failed["feedback_delivered"])
    ].copy()

    model_specs = [
        (
            "M1_unadjusted_gain_ITT",
            "score_gain_pp ~ C(feedback_type, Treatment('no_feedback'))",
            failed,
        ),
        (
            "M2_lab_FE_gain_ITT",
            "score_gain_pp ~ C(feedback_type, Treatment('no_feedback')) + C(lab)",
            failed,
        ),
        (
            "M3_ANCOVA_lab_FE_first_score_ITT",
            "score_gain_pp ~ C(feedback_type, Treatment('no_feedback')) + first_score_pct + C(lab)",
            failed,
        ),
        (
            "M4_lab_FE_norm_gain_ITT",
            "normalized_gain ~ C(feedback_type, Treatment('no_feedback')) + C(lab)",
            failed.dropna(subset=["normalized_gain"]).copy(),
        ),
        (
            "M5_ANCOVA_lab_FE_first_score_PerProtocol",
            "score_gain_pp ~ C(feedback_type, Treatment('no_feedback')) + first_score_pct + C(lab)",
            per_protocol,
        ),
    ]

    rows = []
    for name, formula, df_mod in model_specs:
        fit = smf.ols(formula, data=df_mod).fit(
            cov_type="cluster", cov_kwds={"groups": df_mod["student_id"]}
        )
        ci = fit.conf_int(alpha=0.05)
        for term in fit.params.index:
            if "feedback_type" in term or term in ("Intercept", "first_score_pct"):
                rows.append({
                    "model": name,
                    "term": term,
                    "beta": float(fit.params[term]),
                    "se_cluster": float(fit.bse[term]),
                    "ci95_low": float(ci.loc[term, 0]),
                    "ci95_high": float(ci.loc[term, 1]),
                    "t_stat": float(fit.tvalues[term]),
                    "p_value": float(fit.pvalues[term]),
                    "r2": float(fit.rsquared),
                    "adj_r2": float(fit.rsquared_adj),
                    "n_obs": int(fit.nobs),
                    "n_clusters": int(df_mod["student_id"].nunique()),
                })
    return pd.DataFrame(rows)


def compute_balance_by_lab(units: pd.DataFrame) -> pd.DataFrame:
    """Compute per-lab randomization balance across arms."""
    rows = []
    for lab in sorted(RANDOMIZED_LABS):
        sub_lab = units[units["lab"] == lab]
        for arm in ARMS:
            grp = sub_lab[sub_lab["feedback_type"] == arm]
            failed = grp[grp["first_attempt_failed"]]
            rows.append({
                "lab": lab,
                "feedback_type": arm,
                "student_lab_units": int(len(grp)),
                "first_attempt_failed": int(len(failed)),
                "failed_first_rate": float(len(failed) / len(grp)) if len(grp) else np.nan,
                "first_score_mean_all": float(grp["first_score_pct"].mean()) if len(grp) else np.nan,
                "first_score_mean_failed": float(failed["first_score_pct"].mean()) if len(failed) else np.nan,
            })
    return pd.DataFrame(rows)


def summarize(units: pd.DataFrame, seed: int = 42, n_resamples: int = 5000) -> pd.DataFrame:
    """Per-arm descriptive balance, delivery, attrition, and outcome summary."""
    failed_first = units[units["first_attempt_failed"]]
    rows = []
    for arm in ARMS:
        group = units[units["feedback_type"] == arm]
        failed = failed_first[failed_first["feedback_type"] == arm]
        full_ok = failed[failed["eventual_full_pass"]]

        gain_lo, gain_hi = cluster_bootstrap_ci(
            failed, "score_gain_pp", seed=seed, n_resamples=n_resamples
        )
        norm_lo, norm_hi = cluster_bootstrap_ci(
            failed, "normalized_gain", seed=seed, n_resamples=n_resamples
        )
        att_lo, att_hi = cluster_bootstrap_ci(
            full_ok, "attempts_to_full_pass", seed=seed, n_resamples=n_resamples
        )

        n_group = int(len(group))
        n_failed = int(len(failed))
        n_retry = int(failed["retried"].sum())
        n_attrition = n_failed - n_retry
        n_full = int(failed["eventual_full_pass"].sum())
        n_deliv_all = int(group["feedback_delivered"].sum())
        n_deliv_failed = int(failed["feedback_delivered"].sum())

        # Final score categories among initially failing units (0 / partial / 100)
        n_final_zero = int((failed["final_score_pct"] <= 1e-6).sum())
        n_final_full = int((failed["final_score_pct"] >= 99.999).sum())
        n_final_partial = n_failed - n_final_zero - n_final_full

        att_vals = full_ok["attempts_to_full_pass"].dropna().to_numpy(dtype=float)
        time_vals = full_ok["time_to_full_pass_min"].dropna().to_numpy(dtype=float)

        rows.append({
            "feedback_type": arm,
            "student_lab_units": n_group,
            "unique_students": int(group["student_id"].nunique()),
            "first_attempt_failed": n_failed,
            "failed_first_rate": float(n_failed / n_group) if n_group else np.nan,
            "first_score_mean_all": float(group["first_score_pct"].mean()) if n_group else np.nan,
            "first_score_sd_all": float(group["first_score_pct"].std(ddof=1)) if n_group > 1 else np.nan,
            "first_score_mean_failed": float(failed["first_score_pct"].mean()) if n_failed else np.nan,
            "first_score_sd_failed": float(failed["first_score_pct"].std(ddof=1)) if n_failed > 1 else np.nan,
            "first_score_median_failed": float(failed["first_score_pct"].median()) if n_failed else np.nan,
            "retry_count_after_first_failure": n_retry,
            "retry_rate_after_first_failure": float(n_retry / n_failed) if n_failed else np.nan,
            "attrition_no_retry_count": n_attrition,
            "attrition_no_retry_rate": float(n_attrition / n_failed) if n_failed else np.nan,
            "feedback_delivered_units": n_deliv_all,
            "feedback_delivered_failed_units": n_deliv_failed,
            "feedback_delivery_rate_among_failed": float(n_deliv_failed / n_failed) if n_failed else np.nan,
            "eventual_full_pass_count_after_first_failure": n_full,
            "eventual_full_pass_rate_after_first_failure": float(n_full / n_failed) if n_failed else np.nan,
            "final_score_zero_count": n_final_zero,
            "final_score_partial_count": n_final_partial,
            "final_score_full_count": n_final_full,
            "mean_score_gain_pp_after_first_failure": float(failed["score_gain_pp"].mean()) if n_failed else np.nan,
            "sd_score_gain_pp_after_first_failure": float(failed["score_gain_pp"].std(ddof=1)) if n_failed > 1 else np.nan,
            "score_gain_cluster_ci95_low": gain_lo,
            "score_gain_cluster_ci95_high": gain_hi,
            "mean_normalized_gain_after_first_failure": float(failed["normalized_gain"].mean()) if n_failed else np.nan,
            "norm_gain_cluster_ci95_low": norm_lo,
            "norm_gain_cluster_ci95_high": norm_hi,
            "mean_attempts_to_full_pass": float(np.mean(att_vals)) if len(att_vals) else np.nan,
            "median_attempts_to_full_pass": float(np.median(att_vals)) if len(att_vals) else np.nan,
            "iqr_attempts_to_full_pass": float(np.percentile(att_vals, 75) - np.percentile(att_vals, 25)) if len(att_vals) else np.nan,
            "attempts_cluster_ci95_low": att_lo,
            "attempts_cluster_ci95_high": att_hi,
            "median_time_to_full_pass_min": float(np.median(time_vals)) if len(time_vals) else np.nan,
            "iqr_time_to_full_pass_min": float(np.percentile(time_vals, 75) - np.percentile(time_vals, 25)) if len(time_vals) else np.nan,
        })
    return pd.DataFrame(rows)


def build_metadata(units: pd.DataFrame, seed: int, n_resamples: int) -> dict:
    """Compile randomization checks, balance tests, and runtime metadata."""
    arms_per_student = units.groupby("student_id")["feedback_type"].nunique().value_counts().sort_index()
    contingency_fail = pd.crosstab(units["feedback_type"], units["first_attempt_failed"])
    chi2_fail, p_fail, _, _ = stats.chi2_contingency(contingency_fail)

    failed = units[units["first_attempt_failed"]]
    f_first, p_first = stats.f_oneway(
        *[failed.loc[failed["feedback_type"] == arm, "first_score_pct"].to_numpy() for arm in ARMS]
    )

    return {
        "random_seed": seed,
        "bootstrap_resamples": n_resamples,
        "randomized_labs": sorted(RANDOMIZED_LABS),
        "total_student_lab_units": int(len(units)),
        "unique_students_in_randomized_labs": int(units["student_id"].nunique()),
        "total_failed_first_units": int(failed.shape[0]),
        "unique_students_in_failed_first": int(failed["student_id"].nunique()),
        "distinct_arms_per_student_counts": {str(k): int(v) for k, v in arms_per_student.items()},
        "balance_failed_first_chi2": float(chi2_fail),
        "balance_failed_first_p": float(p_fail),
        "balance_first_score_failed_anova_F": float(f_first),
        "balance_first_score_failed_anova_p": float(p_first),
        "environment": {
            "os": f"{platform.system()}-{platform.release()}",
            "architecture": platform.machine(),
            "python_version": platform.python_version(),
            "numpy_version": np.__version__,
            "pandas_version": pd.__version__,
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--resamples", type=int, default=5000)
    args = parser.parse_args()

    units = submission_outcomes(args.input)
    summary = summarize(units, seed=args.seed, n_resamples=args.resamples)
    contrasts = compute_pairwise_contrasts(units, seed=args.seed, n_resamples=args.resamples)
    regressions = fit_cluster_regressions(units)
    balance_lab = compute_balance_by_lab(units)
    metadata = build_metadata(units, seed=args.seed, n_resamples=args.resamples)

    out_dir = args.output.parent
    out_dir.mkdir(parents=True, exist_ok=True)

    summary.to_csv(args.output, index=False)
    contrasts.to_csv(out_dir / "progfeed_pairwise_contrasts.csv", index=False)
    regressions.to_csv(out_dir / "progfeed_regression_results.csv", index=False)
    balance_lab.to_csv(out_dir / "progfeed_balance_by_lab.csv", index=False)
    (out_dir / "progfeed_analysis_metadata.json").write_text(
        json.dumps(metadata, indent=2), encoding="utf-8"
    )

    print(f"Randomized-lab student-lab units : {len(units)} ({units['student_id'].nunique()} unique students)")
    print(f"Initially failing units          : {int(units['first_attempt_failed'].sum())}")
    print("\n=== 1. Per-Arm Summary ===")
    show_sum = [
        "feedback_type", "student_lab_units", "first_attempt_failed", "failed_first_rate",
        "first_score_mean_failed", "attrition_no_retry_rate", "feedback_delivery_rate_among_failed",
        "eventual_full_pass_rate_after_first_failure", "mean_score_gain_pp_after_first_failure",
        "mean_normalized_gain_after_first_failure", "median_attempts_to_full_pass",
    ]
    print(summary[show_sum].to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print("\n=== 2. Pairwise Contrasts (Student-Cluster Bootstrap & Holm) ===")
    show_c = [
        "outcome", "analysis_set", "contrast_role", "arm_a", "arm_b",
        "diff_a_minus_b", "ci95_low", "ci95_high", "p_boot_two_sided", "p_boot_holm", "hedges_g",
    ]
    print(contrasts[show_c].to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print("\n=== 3. Cluster-Robust OLS Regressions ===")
    print(regressions.to_string(index=False, float_format=lambda x: f"{x:.3f}"))

    print("\n=== 4. Randomization & Balance Metadata ===")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
