#!/usr/bin/env bash
# Run a controlled experiment against one architecture.
#
# Usage:
#   ./scripts/run_experiment.sh monolith balanced 60 20
#   ./scripts/run_experiment.sh component-isolated reporting_heavy 120 30
#   ./scripts/run_experiment.sh microservices burst 90 25
#
# Args: <architecture> <workload> <duration_seconds> <users>
set -euo pipefail

ARCH="${1:-monolith}"
WORKLOAD="${2:-balanced}"
DURATION="${3:-60}"
USERS="${4:-10}"
SPAWN_RATE="${5:-5}"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

mkdir -p load-testing/results benchmarks/results

case "$ARCH" in
  monolith)
    HOST="http://localhost:8000"
    PROFILE="monolith"
    REPORTING_REPLICAS=1
    TOTAL_REPLICAS=1
    ;;
  component-isolated)
    HOST="http://localhost:8080"
    PROFILE="component-isolated"
    REPORTING_REPLICAS="${REPORTING_REPLICAS:-1}"
    TOTAL_REPLICAS=$((3 + REPORTING_REPLICAS))  # auth+payments+notifications + reporting
    ;;
  microservices)
    HOST="http://localhost:8081"
    PROFILE="microservices"
    REPORTING_REPLICAS="${REPORTING_REPLICAS:-1}"
    TOTAL_REPLICAS=$((3 + REPORTING_REPLICAS))
    ;;
  *)
    echo "Unknown architecture: $ARCH"
    exit 1
    ;;
esac

RUN_ID="${ARCH}_${WORKLOAD}_$(date +%Y%m%d_%H%M%S)"
STATS_FILE="load-testing/results/${RUN_ID}_stats.csv"
JSON_OUT="benchmarks/results/${RUN_ID}.json"

echo "==> Ensuring architecture is up: $ARCH"
docker compose --profile "$PROFILE" up -d
sleep 8

echo "==> Running Locust: workload=$WORKLOAD users=$USERS duration=${DURATION}s host=$HOST"
# Prefer local locust if available, else use docker profile
if command -v locust >/dev/null 2>&1; then
  LOCUST_WORKLOAD="$WORKLOAD" locust \
    -f load-testing/locustfile.py \
    --host "$HOST" \
    --headless \
    -u "$USERS" \
    -r "$SPAWN_RATE" \
    -t "${DURATION}s" \
    --csv "load-testing/results/${RUN_ID}" \
    --only-summary
else
  echo "Locust not found locally. Install with: pip install locust"
  echo "Or run via docker compose --profile loadtest (manual host configuration required)."
  exit 1
fi

echo "==> Collecting metrics"
python benchmarks/collect_metrics.py \
  --locust-stats "$STATS_FILE" \
  --architecture "$ARCH" \
  --run-id "$RUN_ID" \
  --output "$JSON_OUT" \
  --replicas "$TOTAL_REPLICAS" \
  --reporting-replicas "$REPORTING_REPLICAS"

echo "Results: $JSON_OUT"
echo "Stats:   $STATS_FILE"
