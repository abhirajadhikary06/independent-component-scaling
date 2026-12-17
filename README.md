# Independent Component Scaling

**Experimental research system** comparing traditional monoliths, component-isolated modular monoliths, and microservices under controlled, reproducible workloads.

## Hypothesis under test

> Components within a modular monolithic application can be independently scaled without requiring the entire application infrastructure to scale.

This repository does **not** assume the hypothesis is true. It provides three functionally equivalent implementations, identical business logic, shared data model, Locust workloads, metrics collection and analysis tooling so that the claim can be measured objectively.

## Architectures

| Architecture | Codebase | Release | Runtime | Independent scaling |
|---|---|---|---|---|
| **Traditional monolith** | One | One | Single process per replica | No – scale whole app |
| **Component-isolated modular monolith** | One | One | One process/container per component role | Yes – scale workers by role |
| **Microservices** | Separate services | Independent images | One process per service | Yes – scale services |

The component-isolated variant is a **multi-process / multi-container modular monolith**: shared modules, shared domain models, shared version, but separate FastAPI workers selected by `APP_ROLE`.

## Four business components

1. **Authentication** – register, login, token generation, user retrieval (bcrypt + JWT; no plaintext passwords).
2. **Payments** – create / retrieve / update simulated payments.
3. **Reporting** – deterministic CPU-intensive analytical work (SHA-256 iteration count controlled by intensity).
4. **Notifications** – create and simulate delivery with configurable I/O delay.

## Repository layout

```
independent-component-scaling/
├── shared/                  # Models, schemas, services, DB, config (shared by all)
├── implementations/
│   ├── monolith/            # Traditional single-process app
│   ├── component_isolated/  # Multi-worker modular monolith (Python package name)
│   └── microservices/       # Four independent services
├── infrastructure/          # Postgres, Prometheus, Nginx ingress configs
├── load-testing/            # Locust + workload profiles
├── benchmarks/              # Metric collection & Matplotlib analysis
├── tests/                   # Pytest unit/integration tests
├── docs/                    # Research documentation
├── scripts/                 # setup.sh, run_experiment.sh
└── docker-compose.yml       # Profiles: monolith | component-isolated | microservices | monitoring | loadtest
```

> Note: The required structure name `component-isolated` uses a hyphen; the importable Python package is `component_isolated` (underscore). Dockerfiles and Compose reference the underscore package path.

## Prerequisites

- Docker Engine + Docker Compose v2
- Python 3.12+ (for local tests and analysis)
- Optional: Locust, Pandas, Matplotlib on the host for experiments outside containers

## Quick start

```bash
# 1. Build and start Postgres
chmod +x scripts/*.sh
./scripts/setup.sh

# 2a. Traditional monolith (port 8000)
docker compose --profile monolith up -d
curl http://localhost:8000/health

# 2b. Component-isolated (ingress port 8080)
docker compose --profile component-isolated up -d
curl http://localhost:8080/health
# Scale ONLY reporting workers (auth/payments/notifications unchanged):
docker compose --profile component-isolated up -d --scale ci-reporting=4

# 2c. Microservices (ingress port 8081)
docker compose --profile microservices up -d
curl http://localhost:8081/health

# 3. Monitoring (optional)
docker compose --profile monitoring up -d
# Prometheus :9090  Grafana :3000 (admin/admin)
```

**Do not run all three application architectures simultaneously during comparative benchmarks** unless the experiment explicitly requires it. They share the same Postgres instance by design (controlled variable).

## API surface (identical across architectures)

| Method | Path | Component |
|--------|------|-----------|
| POST | `/auth/register` | Auth |
| POST | `/auth/login` | Auth |
| GET | `/auth/users/{user_id}` | Auth |
| POST | `/payments` | Payments |
| GET | `/payments/{payment_id}` | Payments |
| PATCH | `/payments/{payment_id}/status` | Payments |
| POST | `/reports/generate` | Reporting |
| GET | `/reports/{report_id}` | Reporting |
| POST | `/notifications` | Notifications |
| GET | `/notifications/{notification_id}` | Notifications |
| GET | `/health` | All |
| GET | `/metrics` | All (Prometheus) |

Demo users (seeded on monolith start / available after first init):

| Email | Password |
|-------|----------|
| alice@example.com | password123 |
| bob@example.com | password123 |
| carol@example.com | password123 |
| dave@example.com | password123 |
| eve@example.com | password123 |

## Independent scaling (component-isolated)

```bash
# Baseline: 1 worker per role
docker compose --profile component-isolated up -d

# Scale reporting to 6 workers without changing other roles
docker compose --profile component-isolated up -d --scale ci-reporting=6

# Verify replica counts
docker compose --profile component-isolated ps
```

On Docker Desktop, Compose `deploy.replicas` / `--scale` behaviour can differ from Linux Engine. Prefer Linux hosts for reproducible scaling experiments. Document any platform limitations in your results.

## Load testing

```bash
# Install Locust on the host
pip install locust

# Balanced workload against monolith
LOCUST_WORKLOAD=balanced locust -f load-testing/locustfile.py \
  --host http://localhost:8000 --headless -u 20 -r 5 -t 60s \
  --csv load-testing/results/monolith_balanced

# Reporting-heavy against component-isolated ingress
LOCUST_WORKLOAD=reporting_heavy locust -f load-testing/locustfile.py \
  --host http://localhost:8080 --headless -u 30 -r 5 -t 120s \
  --csv load-testing/results/ci_reporting_heavy

# Or use the experiment helper
./scripts/run_experiment.sh monolith balanced 60 20
./scripts/run_experiment.sh component-isolated reporting_heavy 120 30
./scripts/run_experiment.sh microservices reporting_heavy 120 30
```

## Benchmark analysis

```bash
pip install pandas matplotlib

python benchmarks/collect_metrics.py \
  --locust-stats load-testing/results/monolith_balanced_stats.csv \
  --architecture monolith \
  --run-id monolith_balanced_1 \
  --output benchmarks/results/monolith_balanced_1.json \
  --replicas 1 --reporting-replicas 1 --cpu-limit 1.0 --memory-limit-mb 512

python benchmarks/analyze_results.py \
  --inputs benchmarks/results/*.json \
  --outdir benchmarks/plots \
  --report docs/results/comparison.md
```

Results are **never fabricated**. Empty templates and instructions are provided until real runs complete.

## Tests

```bash
pip install -r implementations/monolith/requirements.txt pytest
PYTHONPATH=. pytest tests/ -v
```

Coverage includes:

- Auth register/login and password hashing
- Payment lifecycle
- Deterministic reporting computation
- Notification delivery simulation
- Component-isolated worker route isolation (auth worker exposes only `/auth/*`)

## Environment variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `DATABASE_URL` | `postgresql+psycopg://ics:ics_secret@postgres:5432/ics_db` | SQLAlchemy URL |
| `APP_ROLE` | `all` / `auth` / … | Worker role for component-isolated |
| `JWT_SECRET` | research placeholder | Token signing |
| `REPORTING_BASE_ITERATIONS` | `50000` | CPU work base |
| `REPORTING_INTENSITY_FACTOR` | `1.0` | Multiplier |
| `NOTIFICATION_BASE_DELAY_MS` | `20` | Simulated I/O delay |
| `LOCUST_WORKLOAD` | `balanced` | Locust profile selector |

## Design decisions (experimental validity)

- **Shared PostgreSQL** across all architectures: isolates the scaling variable from database topology. Documented as a controlled shared-database microservices variant.
- **Identical business services** in `shared/services/`: no duplicated logic that could bias one architecture.
- **Deterministic reporting workload**: fixed hash iterations, not busy-wait loops.
- **Lightweight Nginx ingress** for component-isolated and microservices: path-based routing only; not intended as a bottleneck.
- **Resource limits** declared in Compose for comparable budgets.

## Known limitations

- Docker Compose on Desktop may not enforce `deploy.resources` the same way as Swarm/Linux.
- Single shared DB will exhibit contention under extreme load (intentionally observed).
- Locust generator capacity can cap measured throughput.
- No Kubernetes / service mesh / message bus in the baseline (by design).

## Remaining experimental tasks

1. Run ≥ 3 repetitions per architecture × workload on a documented host.
2. Capture `docker stats` or cAdvisor utilisation during runs.
3. Measure latency of *unaffected* components while scaling reporting.
4. Complete literature review with verified sources only.
5. Populate `docs/results/` with real figures and statistical summaries.

## License

MIT – see [LICENSE](LICENSE).
