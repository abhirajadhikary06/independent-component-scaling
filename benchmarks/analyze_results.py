#!/usr/bin/env python3
"""
Analyze and compare benchmark results across architectures.

Usage:
  python benchmarks/analyze_results.py \
    --inputs benchmarks/results/*.json \
    --outdir benchmarks/plots \
    --report docs/results/comparison.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def load_results(paths: list[Path]) -> pd.DataFrame:
    records = []
    for p in paths:
        data = json.loads(p.read_text())
        m = data.get("application_metrics", {})
        records.append({
            "architecture": data.get("architecture"),
            "run_id": data.get("run_id"),
            "rps": m.get("rps"),
            "p50_ms": m.get("median_ms"),
            "p95_ms": m.get("p95_ms"),
            "p99_ms": m.get("p99_ms"),
            "error_rate": m.get("error_rate"),
            "request_count": m.get("request_count"),
            "cpu_cores": data.get("allocated_resources", {}).get("cpu_cores"),
            "memory_mb": data.get("allocated_resources", {}).get("memory_mb"),
            "reporting_replicas": data.get("replicas", {}).get("reporting"),
            "total_replicas": data.get("replicas", {}).get("total"),
        })
    return pd.DataFrame(records)


def plot_latency(df: pd.DataFrame, outdir: Path) -> None:
    if df.empty:
        return
    fig, ax = plt.subplots(figsize=(8, 5))
    arches = df["architecture"].unique()
    x = range(len(arches))
    width = 0.25
    for i, metric in enumerate(["p50_ms", "p95_ms", "p99_ms"]):
        vals = [df[df["architecture"] == a][metric].mean() for a in arches]
        ax.bar([xi + i * width for xi in x], vals, width, label=metric)
    ax.set_xticks([xi + width for xi in x])
    ax.set_xticklabels(arches, rotation=15)
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Latency Comparison (P50 / P95 / P99)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(outdir / "latency_comparison.png", dpi=150)
    plt.close(fig)


def plot_throughput(df: pd.DataFrame, outdir: Path) -> None:
    if df.empty:
        return
    fig, ax = plt.subplots(figsize=(7, 4))
    grouped = df.groupby("architecture")["rps"].mean()
    grouped.plot(kind="bar", ax=ax, color="steelblue")
    ax.set_ylabel("Requests / second")
    ax.set_title("Throughput Comparison")
    ax.set_xlabel("")
    fig.tight_layout()
    fig.savefig(outdir / "throughput_comparison.png", dpi=150)
    plt.close(fig)


def plot_resources(df: pd.DataFrame, outdir: Path) -> None:
    if df.empty:
        return
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    df.groupby("architecture")["cpu_cores"].mean().plot(kind="bar", ax=axes[0], color="coral")
    axes[0].set_title("Allocated CPU cores")
    axes[0].set_xlabel("")
    df.groupby("architecture")["memory_mb"].mean().plot(kind="bar", ax=axes[1], color="seagreen")
    axes[1].set_title("Allocated Memory (MB)")
    axes[1].set_xlabel("")
    fig.tight_layout()
    fig.savefig(outdir / "resource_allocation.png", dpi=150)
    plt.close(fig)


def write_report(df: pd.DataFrame, report_path: Path) -> None:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Comparative Benchmark Report",
        "",
        f"Generated from {len(df)} result file(s).",
        "",
        "## Summary Table",
        "",
    ]
    if df.empty:
        lines.append("_No results available. Run experiments and collect metrics first._")
    else:
        summary = df.groupby("architecture").agg({
            "rps": "mean",
            "p50_ms": "mean",
            "p95_ms": "mean",
            "p99_ms": "mean",
            "error_rate": "mean",
            "cpu_cores": "mean",
            "memory_mb": "mean",
            "reporting_replicas": "mean",
        }).round(3)
        lines.append(summary.to_markdown())
        lines.extend([
            "",
            "## Interpretation Notes",
            "",
            "- **Monolith**: scaling increases capacity for all components together.",
            "- **Component-isolated**: reporting replicas can increase independently.",
            "- **Microservices**: each service scales independently (separate images).",
            "",
            "Do not treat empty or placeholder runs as evidence. Populate real measurements.",
        ])
    report_path.write_text("\n".join(lines))
    print(f"Wrote report {report_path}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--inputs", nargs="+", type=Path, required=True)
    parser.add_argument("--outdir", type=Path, default=Path("benchmarks/plots"))
    parser.add_argument("--report", type=Path, default=Path("docs/results/comparison.md"))
    args = parser.parse_args()

    existing = [p for p in args.inputs if p.exists()]
    if not existing:
        print("No input files found – writing empty templates.", file=sys.stderr)
        args.outdir.mkdir(parents=True, exist_ok=True)
        write_report(pd.DataFrame(), args.report)
        return 0

    df = load_results(existing)
    args.outdir.mkdir(parents=True, exist_ok=True)
    plot_latency(df, args.outdir)
    plot_throughput(df, args.outdir)
    plot_resources(df, args.outdir)
    write_report(df, args.report)

    # Export CSV
    csv_path = args.outdir / "summary.csv"
    df.to_csv(csv_path, index=False)
    print(f"Wrote {csv_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
