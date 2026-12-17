#!/usr/bin/env bash
# Setup helper for Independent Component Scaling research environment
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

echo "==> Checking prerequisites"
command -v docker >/dev/null || { echo "Docker is required"; exit 1; }
command -v docker compose >/dev/null || command -v docker-compose >/dev/null || {
  echo "Docker Compose is required"; exit 1;
}

echo "==> Creating result directories"
mkdir -p load-testing/results benchmarks/results benchmarks/plots docs/results

echo "==> Building images (all profiles)"
docker compose --profile monolith --profile component-isolated --profile microservices build

echo "==> Starting PostgreSQL"
docker compose up -d postgres
echo "Waiting for Postgres..."
sleep 5
docker compose exec postgres pg_isready -U ics -d ics_db

echo "Setup complete."
echo ""
echo "Next steps:"
echo "  # Start traditional monolith"
echo "  docker compose --profile monolith up -d"
echo ""
echo "  # Start component-isolated (scale reporting independently)"
echo "  docker compose --profile component-isolated up -d"
echo "  docker compose --profile component-isolated up -d --scale ci-reporting=4"
echo ""
echo "  # Start microservices"
echo "  docker compose --profile microservices up -d"
echo ""
echo "  # Run unit tests (local Python 3.12+)"
echo "  pip install -r implementations/monolith/requirements.txt pytest"
echo "  PYTHONPATH=. pytest tests/"
