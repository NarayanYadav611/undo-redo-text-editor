"""Generate publication-quality graphs and summary from benchmark_results.csv."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib.pyplot as plt

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "benchmarks" / "benchmark_results.csv"
GRAPHS_DIR = PROJECT_ROOT / "graphs"


def load_rows() -> list[dict]:
    with open(CSV_PATH, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def _style_ax(ax) -> None:
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def plot_execution_time(rows: list[dict]) -> None:
    """Graph 1: Total execution time vs operation count (100 KB document)."""
    op_rows = [r for r in rows if r["suite"] == "op_scaling"]
    snap = sorted([r for r in op_rows if r["approach"] == "SnapshotEditor"], key=lambda r: int(r["op_count"]))
    cmd = sorted([r for r in op_rows if r["approach"] == "CommandEditor"], key=lambda r: int(r["op_count"]))

    ops = [int(r["op_count"]) for r in snap]
    snap_mean = [float(r["total_ms_mean"]) for r in snap]
    snap_std = [float(r["total_ms_std"]) for r in snap]
    cmd_mean = [float(r["total_ms_mean"]) for r in cmd]
    cmd_std = [float(r["total_ms_std"]) for r in cmd]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.errorbar(ops, snap_mean, yerr=snap_std, marker="o", linewidth=2, capsize=4, label="Approach A: SnapshotEditor", color="#D95F02")
    ax.errorbar(ops, cmd_mean, yerr=cmd_std, marker="s", linewidth=2, capsize=4, label="Approach B: CommandEditor", color="#1B9E77")

    ax.set_title("Execution Time vs. Operation Count (100 KB Document)", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Number of Operations (count)", fontsize=10)
    ax.set_ylabel("Total Execution Time (ms)", fontsize=10)
    ax.legend(frameon=True)
    _style_ax(ax)
    fig.tight_layout()
    fig.savefig(GRAPHS_DIR / "execution_time.png", dpi=300)
    plt.close(fig)


def plot_memory_comparison(rows: list[dict]) -> None:
    """Graph 2: Peak memory usage vs document size (500 operations)."""
    sz_rows = [r for r in rows if r["suite"] == "size_scaling"]
    snap = sorted([r for r in sz_rows if r["approach"] == "SnapshotEditor"], key=lambda r: int(r["doc_bytes"]))
    cmd = sorted([r for r in sz_rows if r["approach"] == "CommandEditor"], key=lambda r: int(r["doc_bytes"]))

    labels = [r["doc_label"] for r in snap]
    x = list(range(len(labels)))
    width = 0.36

    snap_mem = [float(r["peak_memory_mb_mean"]) for r in snap]
    cmd_mem = [float(r["peak_memory_mb_mean"]) for r in cmd]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    b1 = ax.bar([i - width / 2 for i in x], snap_mem, width, label="Approach A: SnapshotEditor", color="#D95F02")
    b2 = ax.bar([i + width / 2 for i in x], cmd_mem, width, label="Approach B: CommandEditor", color="#1B9E77")

    for bar in b1:
        h = bar.get_height()
        ax.annotate(f"{h:.1f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8)
    for bar in b2:
        h = bar.get_height()
        ax.annotate(f"{h:.2f}", xy=(bar.get_x() + bar.get_width() / 2, h), xytext=(0, 3),
                    textcoords="offset points", ha="center", va="bottom", fontsize=8)

    ax.set_title("Peak Memory Usage vs. Document Size (500 Operations)", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Initial Document Size (bytes / KB / MB)", fontsize=10)
    ax.set_ylabel("Peak Traced Memory (MB)", fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(frameon=True)
    _style_ax(ax)
    fig.tight_layout()
    fig.savefig(GRAPHS_DIR / "memory_comparison.png", dpi=300)
    plt.close(fig)


def plot_latency_comparison(rows: list[dict], metric_col: str, std_col: str, title: str, ylabel: str, out_name: str) -> None:
    """Plot average undo or redo latency across document sizes."""
    sz_rows = [r for r in rows if r["suite"] == "size_scaling"]
    snap = sorted([r for r in sz_rows if r["approach"] == "SnapshotEditor"], key=lambda r: int(r["doc_bytes"]))
    cmd = sorted([r for r in sz_rows if r["approach"] == "CommandEditor"], key=lambda r: int(r["doc_bytes"]))

    labels = [r["doc_label"] for r in snap]
    x = list(range(len(labels)))

    # Convert ms to microseconds (us) for readability
    snap_us = [float(r[metric_col]) * 1000.0 for r in snap]
    snap_std = [float(r[std_col]) * 1000.0 for r in snap]
    cmd_us = [float(r[metric_col]) * 1000.0 for r in cmd]
    cmd_std = [float(r[std_col]) * 1000.0 for r in cmd]

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    ax.errorbar(x, snap_us, yerr=snap_std, marker="o", linewidth=2, capsize=4, label="Approach A: SnapshotEditor", color="#D95F02")
    ax.errorbar(x, cmd_us, yerr=cmd_std, marker="s", linewidth=2, capsize=4, label="Approach B: CommandEditor", color="#1B9E77")

    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Initial Document Size (KB / MB)", fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.legend(frameon=True)
    _style_ax(ax)
    fig.tight_layout()
    fig.savefig(GRAPHS_DIR / out_name, dpi=300)
    plt.close(fig)


def main() -> None:
    GRAPHS_DIR.mkdir(parents=True, exist_ok=True)
    rows = load_rows()
    plot_execution_time(rows)
    plot_memory_comparison(rows)
    plot_latency_comparison(
        rows,
        "avg_undo_ms_mean",
        "avg_undo_ms_std",
        "Average Undo Latency vs. Document Size (500 Operations)",
        "Average Undo Latency (microseconds)",
        "undo_latency.png",
    )
    plot_latency_comparison(
        rows,
        "avg_redo_ms_mean",
        "avg_redo_ms_std",
        "Average Redo Latency vs. Document Size (500 Operations)",
        "Average Redo Latency (microseconds)",
        "redo_latency.png",
    )
    print("Generated 4 benchmark graphs in graphs/:")
    for p in sorted(GRAPHS_DIR.glob("*.png")):
        print(" -", p.name)


if __name__ == "__main__":
    main()
