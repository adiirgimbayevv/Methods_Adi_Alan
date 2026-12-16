"""Create clean IEEE publication-ready figures from the empirical ProgFeed analysis.

Follows strict IEEE visualization standards (per Peer Reviews R1 & R2):
  - No duplicate embedded main titles inside figure images (titles live in captions)
  - Explicit physical units and sample sizes (n) on axis labels
  - Okabe-Ito colorblind-safe palette + distinct markers, line styles, and hatching
  - Replaces degenerate ceiling-collapsed final-score boxplot with outcome breakdown
    (0% / Partial / 100%) and ECDF of attempts to full credit
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from analyze_progfeed import (
    DEFAULT_INPUT,
    compute_pairwise_contrasts,
    fit_cluster_regressions,
    submission_outcomes,
    summarize,
)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "reports" / "figures"

# Okabe-Ito colorblind-safe palette
C_BLUE = "#0072B2"
C_ORANGE = "#D55E00"
C_GREEN = "#009E73"
C_GOLD = "#E69F00"
C_GRAY = "#4D4D4D"


def apply_ieee_style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.labelsize": 8.8,
        "axes.labelweight": "bold",
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
        "legend.fontsize": 7.6,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "figure.dpi": 150,
        "savefig.dpi": 300,
    })


def save(fig: plt.Figure, name: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / f"{name}.pdf", bbox_inches="tight")
    fig.savefig(OUT / f"{name}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_ieee_main_results(
    units: pd.DataFrame,
    summary: pd.DataFrame,
    contrasts: pd.DataFrame,
    regressions: pd.DataFrame,
) -> None:
    """Two-panel IEEE figure (fig3_feedback_score_gain):
      (a) Pairwise score-gain contrasts (Unadjusted ITT vs ANCOVA Lab-FE + First Score)
      (b) Efficiency: Mean attempts to full credit by arm with 95% cluster-bootstrap CIs
    """
    apply_ieee_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.85))

    # --- Panel (a): Between-Arm Score-Gain Contrasts (Unadjusted vs ANCOVA Adjusted) ---
    itt_gain = contrasts[
        (contrasts["outcome"] == "score_gain_pp")
        & (contrasts["analysis_set"] == "ITT (all initially failing)")
    ].copy()

    m3 = regressions[regressions["model"] == "M3_ANCOVA_lab_FE_first_score_ITT"].set_index("term")
    nl_term = "C(feedback_type, Treatment('no_feedback'))[T.nl]"
    tc_term = "C(feedback_type, Treatment('no_feedback'))[T.tc]"

    contrast_labels = [
        "NL vs. None\n(primary)",
        "TC vs. None\n(secondary)",
        "NL vs. TC\n(secondary)",
    ]
    pair_keys = [("nl", "no_feedback"), ("tc", "no_feedback"), ("nl", "tc")]
    y_pos = np.arange(len(pair_keys))[::-1]

    raw_est, raw_lo, raw_hi = [], [], []
    for a, b in pair_keys:
        row = itt_gain[(itt_gain["arm_a"] == a) & (itt_gain["arm_b"] == b)].iloc[0]
        raw_est.append(row["diff_a_minus_b"])
        raw_lo.append(row["ci95_low"])
        raw_hi.append(row["ci95_high"])

    # Adjusted estimates from M3 ANCOVA (Lab FE + First-Attempt Score)
    import statsmodels.formula.api as smf
    failed_df = units[units["first_attempt_failed"]].copy()
    m3_tc_ref = smf.ols(
        "score_gain_pp ~ C(feedback_type, Treatment('tc')) + first_score_pct + C(lab)",
        data=failed_df,
    ).fit(cov_type="cluster", cov_kwds={"groups": failed_df["student_id"]})
    nltc_term = "C(feedback_type, Treatment('tc'))[T.nl]"
    ci_tc_ref = m3_tc_ref.conf_int(alpha=0.05)

    adj_est = np.array([
        m3.loc[nl_term, "beta"],
        m3.loc[tc_term, "beta"],
        float(m3_tc_ref.params[nltc_term]),
    ])
    adj_lo = np.array([
        m3.loc[nl_term, "ci95_low"],
        m3.loc[tc_term, "ci95_low"],
        float(ci_tc_ref.loc[nltc_term, 0]),
    ])
    adj_hi = np.array([
        m3.loc[nl_term, "ci95_high"],
        m3.loc[tc_term, "ci95_high"],
        float(ci_tc_ref.loc[nltc_term, 1]),
    ])

    ax1.axvline(0.0, color="#666666", linestyle="--", linewidth=1.0, zorder=1)
    offset = 0.15

    # Plot Unadjusted ITT contrasts
    raw_err = np.vstack([
        np.array(raw_est) - np.array(raw_lo),
        np.array(raw_hi) - np.array(raw_est),
    ])
    ax1.errorbar(
        raw_est, y_pos + offset, xerr=raw_err, fmt="o", markersize=5.2,
        color=C_BLUE, ecolor=C_BLUE, elinewidth=1.6, capsize=3.5,
        label="Unadjusted ITT (cluster boot.)", zorder=3,
    )

    # Plot ANCOVA-adjusted contrasts for all three pairwise comparisons
    adj_err = np.vstack([adj_est - adj_lo, adj_hi - adj_est])
    ax1.errorbar(
        adj_est, y_pos - offset, xerr=adj_err, fmt="s", markersize=5.0,
        color=C_ORANGE, ecolor=C_ORANGE, elinewidth=1.6, capsize=3.5,
        label="ANCOVA (Lab FE + first score)", zorder=3,
    )

    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(contrast_labels)
    ax1.set_xlabel("Score-gain difference (percentage points)")
    ax1.set_xlim(-14.0, 18.5)
    ax1.set_ylim(-0.55, 3.18)
    ax1.grid(axis="x", alpha=0.25)
    ax1.legend(loc="upper center", frameon=True, framealpha=0.95, edgecolor="#CCCCCC", fontsize=7.2)
    ax1.text(0.0, 1.03, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.2)

    # --- Panel (b): Mean Attempts to Full Credit with 95% Cluster-Bootstrap CI ---
    s_idx = summary.set_index("feedback_type")
    arms = ["no_feedback", "tc", "nl"]
    x_pos = np.arange(len(arms))
    means = np.array([s_idx.loc[a, "mean_attempts_to_full_pass"] for a in arms])
    lo = np.array([s_idx.loc[a, "attempts_cluster_ci95_low"] for a in arms])
    hi = np.array([s_idx.loc[a, "attempts_cluster_ci95_high"] for a in arms])
    n_full = [int(s_idx.loc[a, "eventual_full_pass_count_after_first_failure"]) for a in arms]
    med_min = [s_idx.loc[a, "median_time_to_full_pass_min"] for a in arms]
    colors = [C_BLUE, C_GOLD, C_GREEN]
    markers = ["o", "^", "s"]

    for xi, m, l, h, c, mk in zip(x_pos, means, lo, hi, colors, markers):
        ax2.errorbar(
            xi, m, yerr=[[m - l], [h - m]], fmt=mk, markersize=6.5,
            color=c, ecolor=c, elinewidth=1.8, capsize=4.5, zorder=3,
        )
        ax2.text(
            xi + 0.10, m, f"{m:.2f}", va="center", ha="left",
            fontsize=7.6, fontweight="bold", color="#222222",
        )

    # Significance bracket: NL vs TC (Holm p = 0.022)
    y_brk = 4.48
    ax2.plot([1, 1, 2, 2], [y_brk - 0.08, y_brk, y_brk, y_brk - 0.08], color="#333333", lw=1.0)
    ax2.text(
        1.5, y_brk + 0.05, r"$\Delta = -0.72$ (Holm $p = 0.022$)",
        ha="center", va="bottom", fontsize=7.2, color="#222222",
    )

    # Bracket: NL vs None (raw p = 0.046, Holm p = 0.092)
    y_brk2 = 4.92
    ax2.plot([0, 0, 2, 2], [y_brk2 - 0.08, y_brk2, y_brk2, y_brk2 - 0.08], color="#666666", lw=0.9, ls="--")
    ax2.text(
        1.0, y_brk2 + 0.05, r"$\Delta = -0.49$ ($p = 0.046$, Holm $p = 0.092$)",
        ha="center", va="bottom", fontsize=7.0, color="#444444",
    )

    x_labels = [
        f"No feedback\n(n={n_full[0]})\nmed. {med_min[0]:.1f} min",
        f"Test-case\n(n={n_full[1]})\nmed. {med_min[1]:.1f} min",
        f"Nat.-lang.\n(n={n_full[2]})\nmed. {med_min[2]:.1f} min",
    ]
    ax2.set_xticks(x_pos)
    ax2.set_xticklabels(x_labels, fontsize=7.5)
    ax2.set_ylabel("Submissions to full credit (count)")
    ax2.set_ylim(2.2, 5.45)
    ax2.set_xlim(-0.45, 2.55)
    ax2.grid(axis="y", alpha=0.25)
    ax2.text(0.0, 1.03, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.2)

    fig.tight_layout(w_pad=1.8)
    save(fig, "fig3_feedback_score_gain")


def plot_outcomes_and_ecdf(units: pd.DataFrame, summary: pd.DataFrame) -> None:
    """Two-panel replacement for degenerate final-score boxplot (fig4_final_score_distribution):
      (a) Stacked outcome breakdown (0% / Partial / Full Credit 100%) illustrating ceiling effect
      (b) Empirical CDF (ECDF) of attempts to full credit across arms
    """
    apply_ieee_style()
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 2.85))

    # --- Panel (a): Stacked 100% Bar Chart (0% / Partial / Full 100%) ---
    s_idx = summary.set_index("feedback_type")
    arms = ["no_feedback", "tc", "nl"]
    x_pos = np.arange(len(arms))
    n_fail = np.array([s_idx.loc[a, "first_attempt_failed"] for a in arms], dtype=float)
    p_full = 100.0 * np.array([s_idx.loc[a, "final_score_full_count"] for a in arms]) / n_fail
    p_part = 100.0 * np.array([s_idx.loc[a, "final_score_partial_count"] for a in arms]) / n_fail
    p_zero = 100.0 * np.array([s_idx.loc[a, "final_score_zero_count"] for a in arms]) / n_fail

    width = 0.52
    ax1.bar(x_pos, p_full, width, color=C_GREEN, alpha=0.82, label="Full credit (100%)")
    ax1.bar(
        x_pos, p_part, width, bottom=p_full, color=C_GOLD, alpha=0.88,
        hatch="//", edgecolor="#333333", linewidth=0.5, label="Partial (1–99%)",
    )
    ax1.bar(
        x_pos, p_zero, width, bottom=p_full + p_part, color=C_ORANGE, alpha=0.88,
        hatch="xx", edgecolor="#333333", linewidth=0.5, label="Zero (0%)",
    )

    for xi, pf, a in zip(x_pos, p_full, arms):
        nf = int(s_idx.loc[a, "eventual_full_pass_count_after_first_failure"])
        nt = int(s_idx.loc[a, "first_attempt_failed"])
        ax1.text(
            xi, pf / 2.0, f"{pf:.1f}%\n({nf}/{nt})",
            ha="center", va="center", color="white", fontweight="bold", fontsize=7.5,
        )

    ax1.set_xticks(x_pos)
    ax1.set_xticklabels([
        f"No feedback\n(n={int(n_fail[0])})",
        f"Test-case\n(n={int(n_fail[1])})",
        f"Nat.-lang.\n(n={int(n_fail[2])})",
    ])
    ax1.set_ylabel("Share of initially failing units (%)")
    ax1.set_ylim(0, 118)
    ax1.grid(axis="y", alpha=0.25)
    ax1.legend(loc="upper center", ncol=3, frameon=True, fontsize=6.9, columnspacing=0.8)
    ax1.text(0.0, 1.03, "(a)", transform=ax1.transAxes, fontweight="bold", fontsize=9.2)

    # --- Panel (b): ECDF of Attempts to Full Credit ---
    failed_full = units[units["first_attempt_failed"] & units["eventual_full_pass"]].copy()
    arm_meta = [
        ("no_feedback", "No feedback", C_BLUE, "-", "o"),
        ("tc", "Test-case hint", C_GOLD, "--", "^"),
        ("nl", "Natural-language", C_GREEN, "-.", "s"),
    ]
    max_k = 8
    ks = np.arange(2, max_k + 1)
    for arm, label, color, ls, mk in arm_meta:
        vals = failed_full.loc[failed_full["feedback_type"] == arm, "attempts_to_full_pass"].to_numpy()
        cdf = [100.0 * np.mean(vals <= k) for k in ks]
        ax2.plot(
            ks, cdf, color=color, linestyle=ls, marker=mk, markersize=4.8,
            linewidth=1.8, label=f"{label} (n={len(vals)})",
        )

    ax2.set_xticks(ks)
    ax2.set_xticklabels([str(k) if k < max_k else f"{k}+" for k in ks])
    ax2.set_xlabel("Submissions to reach 100% credit (count)")
    ax2.set_ylabel("Cumulative solved units (%)")
    ax2.set_ylim(0, 105)
    ax2.grid(alpha=0.25)
    ax2.legend(loc="lower right", frameon=True, framealpha=0.92, edgecolor="#CCCCCC")
    ax2.text(0.0, 1.03, "(b)", transform=ax2.transAxes, fontweight="bold", fontsize=9.2)

    fig.tight_layout(w_pad=1.8)
    save(fig, "fig4_final_score_distribution")


def make_figures(data_path: Path = DEFAULT_INPUT) -> None:
    units = submission_outcomes(data_path)
    summary = summarize(units)
    contrasts = compute_pairwise_contrasts(units)
    regressions = fit_cluster_regressions(units)
    plot_ieee_main_results(units, summary, contrasts, regressions)
    plot_outcomes_and_ecdf(units, summary)
    print(f"Exported clean IEEE ProgFeed figures -> {OUT}")


if __name__ == "__main__":
    make_figures()
