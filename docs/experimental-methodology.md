# Experimental Methodology

## Environment

- **Orchestration:** Docker Compose (no Kubernetes for the baseline study).
- **Database:** PostgreSQL 16, single shared instance (controlled variable).
- **Application runtime:** Python 3.12, FastAPI, Uvicorn.
- **Load generation:** Locust.
- **Metrics:** Prometheus application metrics + Locust CSV; optional Grafana.

## Hardware Constraints

Document the host machine used for each experimental campaign:

| Field | Value |
|-------|-------|
| CPU model / cores | _fill in_ |
| RAM | _fill in_ |
| OS | _fill in_ |
| Docker version | _fill in_ |
| Storage | _fill in_ |

## Software Versions

Pinned in `requirements.txt` files and `docker-compose.yml` image tags.
Record exact versions at experiment time via `docker compose images`.

## Workload Characteristics

| Workload | Description | Primary use |
|----------|-------------|-------------|
| balanced | Even request mix across four components | Baseline |
| reporting_heavy | Elevated reporting request proportion | Primary hypothesis test |
| burst | Spike then cool-down (phased) | Recovery / reaction time |

Reporting intensity is controlled by a deterministic SHA-256 iteration count
(`REPORTING_BASE_ITERATIONS × intensity`). Notification latency is a fixed
base delay plus small jitter (configurable).

## Test Protocol

1. **Warm-up:** 30–60 seconds at low concurrency.
2. **Steady-state measurement:** fixed duration (default 60–120 s).
3. **Repetitions:** ≥ 3 runs per architecture × workload configuration.
4. **Isolation:** run only one architecture profile at a time.
5. **Seed data:** identical demo users across architectures.

## Metrics

- Application: RPS, P50/P95/P99 latency, error rate.
- Infrastructure: allocated CPU/memory limits, replica counts, optional actual
  utilisation from `docker stats` or Prometheus node/cAdvisor exporters.
- Scaling: time to add reporting capacity; latency of unaffected components
  during reporting scale-out.

## Statistical Analysis

- Report mean and standard deviation across repetitions.
- Compare architectures with the same workload and comparable total resource
  budgets where applicable.
- Do not claim significance without appropriate tests on repeated runs.

## Threats to Validity

- Shared PostgreSQL is a deliberate control; results may differ under
  database-per-service.
- Docker Desktop / Compose replica behaviour varies by platform.
- Locust client machine capacity can become a bottleneck.
- Deterministic CPU work may not match production analytical queries.
- Network latency inside Compose differs from multi-host deployments.
