"""Scientific figures for supplementary local ETL benchmark measurements.

Addresses Peer Review M6 & m7:
  - Consistent statistic: plots MEDIAN latency + 95% bootstrap CI bands (matching table)
  - Log-scaled axes so small input sizes (100-1,000 rows) are clearly legible
  - No duplicate embedded titles inside figure graphics (IEEE caption convention)
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LOG = logging.getLogger("visualize")
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
COLORS = ["#0072B2", "#D55E00"]
MARKERS = ["o", "s"]
LINESTYLES = ["-", "--"]


def publication_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 150,
        "savefig.dpi": 300,
        "font.family": "DejaVu Sans",
        "axes.labelsize": 9.5,
        "axes.labelweight": "bold",
        "xtick.labelsize": 8.5,
        "ytick.labelsize": 8.5,
        "legend.fontsize": 8.5,
        "lines.linewidth": 1.9,
        "lines.markersize": 5.5,
        "axes.spines.top": False,
        "axes.spines.right": False,
    })


def save_figure(fig: plt.Figure, out_dir: Path, stem: str) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_dir / f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(out_dir / f"{stem}.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def fig1_latency_vs_load(
    summary: pd.DataFrame,
    out_dir: Path = ROOT / "reports/figures",
) -> None:
    """Log-log median aggregation latency with 95% bootstrap CI bands."""
    publication_style()
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    variants = sorted(summary["variant"].unique(), key=lambda s: 0 if "Baseline" in s else 1)
    for i, variant in enumerate(variants):
        group = summary[summary["variant"] == variant].sort_values("load_level")
        x = group["input_rows"].to_numpy()
        y = group["median"].to_numpy()
        low = group["median_ci95_low"].to_numpy()
        high = group["median_ci95_high"].to_numpy()
        ax.plot(x, y, color=COLORS[i], marker=MARKERS[i], linestyle=LINESTYLES[i], label=variant)
        ax.fill_between(x, low, high, color=COLORS[i], alpha=0.22)

    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Input size (graded-test rows, log scale)")
    ax.set_ylabel("Median aggregation latency (ms, log scale)")
    ax.grid(True, which="major", alpha=0.3)
    ax.grid(True, which="minor", alpha=0.12)
    ax.legend(loc="upper left", frameon=True, framealpha=0.92)
    fig.tight_layout()
    save_figure(fig, out_dir, "fig1_latency_vs_load")


def fig2_distribution_boxplot(
    frame: pd.DataFrame,
    out_dir: Path = ROOT / "reports/figures",
) -> None:
    """Log-scaled notched boxplots of aggregation latency across all input sizes."""
    publication_style()
    variants = sorted(frame["variant"].unique(), key=lambda s: 0 if "Baseline" in s else 1)
    loads = sorted(frame["load_level"].unique())
    fig, ax = plt.subplots(figsize=(8.6, 4.3))

    positions, series, colors_for_boxes = [], [], []
    group_width = 0.72
    for load_index, load in enumerate(loads):
        for variant_index, variant in enumerate(variants):
            sample = (
                frame[
                    (frame["load_level"] == load)
                    & (frame["variant"] == variant)
                    & (frame["status"] == "ok")
                ]["latency_ms"]
                .dropna()
                .to_numpy()
            )
            position = load_index + (variant_index - (len(variants) - 1) / 2) * group_width / len(variants)
            positions.append(position)
            series.append(sample)
            colors_for_boxes.append(COLORS[variant_index])

    boxes = ax.boxplot(
        series,
        positions=positions,
        widths=group_width / len(variants) * 0.80,
        notch=True,
        patch_artist=True,
        showmeans=True,
        manage_ticks=False,
        meanprops={"marker": "D", "markerfacecolor": "white", "markeredgecolor": "black", "markersize": 3.8},
        flierprops={"marker": ".", "markersize": 2.5, "alpha": 0.4},
    )
    for index, patch in enumerate(boxes["boxes"]):
        patch.set_facecolor(colors_for_boxes[index])
        patch.set_alpha(0.65)
        patch.set_hatch("//" if index % len(variants) else "")

    ax.set_yscale("log")
    ax.set_xticks(np.arange(len(loads)))
    ax.set_xticklabels([f"{load:,}" for load in loads], rotation=20, ha="right")
    ax.set_xlabel("Input size (graded-test rows)")
    ax.set_ylabel("Aggregation latency (ms, log scale)")
    ax.grid(axis="y", which="major", alpha=0.3)
    ax.grid(axis="y", which="minor", alpha=0.12)
    handles = [
        plt.Line2D([0], [0], color=COLORS[i], marker=MARKERS[i], linestyle="None", label=variants[i])
        for i in range(len(variants))
    ]
    ax.legend(handles=handles, loc="upper left", frameon=True, framealpha=0.92)
    fig.tight_layout()
    save_figure(fig, out_dir, "fig2_distribution_boxplot")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary", type=Path, default=ROOT / "data/processed/metrics_summary.csv")
    parser.add_argument("--raw", type=Path, default=ROOT / "data/raw/test_run.jsonl")
    parser.add_argument("--outdir", type=Path, default=ROOT / "reports/figures")
    args = parser.parse_args()
    summary = pd.read_csv(args.summary)
    with args.raw.open(encoding="utf-8") as stream:
        records = [json.loads(line) for line in stream if line.strip()]
    frame = pd.DataFrame(records)
    frame = frame[frame["phase"] == "benchmark"].copy()
    fig1_latency_vs_load(summary, args.outdir)
    fig2_distribution_boxplot(frame, args.outdir)
    LOG.info("Exported measured benchmark figures to %s", args.outdir)


if __name__ == "__main__":
    main()
