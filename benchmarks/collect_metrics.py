#!/usr/bin/env python3
"""
Collect performance metrics from Locust CSV output and optional Prometheus.

Usage:
  python benchmarks/collect_metrics.py \
    --locust-stats load-testing/results/monolith_stats.csv \
    --architecture monolith \
    --output benchmarks/results/monolith_run1.json
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def parse_locust_stats(path: Path) -> dict[str, Any]:
    """Parse Locust stats CSV (aggregated row preferred)."""
    if not path.exists():
        return {"error": f"File not found: {path}"}

    rows = []
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append(row)

    # Prefer the Aggregated row
    agg = next((r for r in rows if r.get("Name") == "Aggregated" or r.get("Type") == "Aggregated"), None)
    if not agg and rows:
        agg = rows[-1]

    if not agg:
        return {"error": "No data rows in Locust stats"}

    def fnum(key: str, default: float = 0.0) -> float:
        val = agg.get(key, "")
        try:
            return float(val) if val not in ("", "N/A", None) else default
        except ValueError:
            return default

    return {
        "request_count": int(fnum("Request Count")),
        "failure_count": int(fnum("Failure Count")),
        "median_ms": fnum("Median Response Time"),
        "p95_ms": fnum("95%"),
        "p99_ms": fnum("99%"),
        "avg_ms": fnum("Average Response Time"),
        "min_ms": fnum("Min Response Time"),
        "max_ms": fnum("Max Response Time"),
        "rps": fnum("Requests/s"),
        "error_rate": (
            fnum("Failure Count") / max(fnum("Request Count"), 1)
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Collect benchmark metrics")
    parser.add_argument("--locust-stats", type=Path, required=True)
    parser.add_argument("--architecture", required=True, choices=["monolith", "component-isolated", "microservices"])
    parser.add_argument("--run-id", default="run1")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--replicas", type=int, default=1, help="Total application replicas / workers")
    parser.add_argument("--reporting-replicas", type=int, default=1)
    parser.add_argument("--cpu-limit", type=float, default=1.0, help="Allocated CPU cores (sum)")
    parser.add_argument("--memory-limit-mb", type=float, default=512.0)
    args = parser.parse_args()

    locust = parse_locust_stats(args.locust_stats)

    result = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "architecture": args.architecture,
        "run_id": args.run_id,
        "replicas": {
            "total": args.replicas,
            "reporting": args.reporting_replicas,
        },
        "allocated_resources": {
            "cpu_cores": args.cpu_limit,
            "memory_mb": args.memory_limit_mb,
        },
        "application_metrics": locust,
        "notes": "Populate infrastructure metrics (CPU/mem actual) from Prometheus or docker stats after the run.",
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2))
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
