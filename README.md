# Containerized Visit Counter API

Devatrix Engineering Fellowship — DevOps & Cloud Infrastructure, Week 2.

## Problem and solution

An application should behave consistently on another developer's machine without manual installation of Python packages or Redis. This project packages a small Flask API and Redis into a two-service Docker Compose deployment. Redis stores a synthetic visit counter; the API exposes its status, reads the count, and increments it. The deployment isolates Redis, runs the API without root privileges, and retains the counter across container replacement.

## Architecture

```mermaid
flowchart TD
    C[Local client / curl] -->|127.0.0.1:8080| A[Flask + Gunicorn :5000]
    A -->|Private backend network :6379| R[Redis]
    R --> V[(redis_data named volume)]
```

The API joins a frontend bridge and an internal backend network. Redis joins only the backend and publishes no host port. Redis AOF persistence writes to the named volume. Both services have health checks; Compose waits for Redis to become healthy before starting the API. See [architecture](docs/architecture.md).

## Prerequisites

- Ubuntu or another Docker-supported environment with Docker Engine and the Compose v2 plugin (supporting `up --wait`).
- Git, curl and Python 3 on the host for verification and the integration script.
- Internet access for the initial image/dependency downloads; no paid services or datasets.
- Port 8080 available on the local machine, or an alternative configured in `.env`.

## Quick start

From the repository root:

```bash
cp -n .env.example .env
# One command builds the API and starts both services.
docker compose up -d --build --wait --wait-timeout 90
```

The API is available at `http://127.0.0.1:8080`. No host Python package installation is needed for normal deployment. Defaults also allow startup without `.env`. If changing the port, use that port in manual curl commands.

```bash
docker compose ps
curl -i http://127.0.0.1:8080/
curl -i http://127.0.0.1:8080/health
curl -i -X POST http://127.0.0.1:8080/visits
curl -i http://127.0.0.1:8080/visits
```

## API contract

| Method | Endpoint | Behavior | Status |
|---|---|---|---|
| GET | `/` | Service information; no counter change | 200 |
| GET | `/health` | Redis readiness; no counter change | 200 or 503 |
| GET | `/visits` | Read current count (0 when absent) | 200 or 503 |
| POST | `/visits` | Atomically increment count by one | 200 or 503 |

Illustrative responses (not execution evidence):

```json
{"status":"healthy","redis":"connected"}
```

```json
{"visits":1}
```

During a Redis outage, `/health` returns HTTP 503 and `{"status":"unhealthy","redis":"unavailable"}`. Both counter operations return HTTP 503 and `{"error":"counter unavailable"}`. A successful root response only proves that the API process is reachable.

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| APP_PORT | 8080 | Local host port |
| REDIS_HOST | redis | Compose service DNS name |
| REDIS_PORT | 6379 | Redis container port |
| REDIS_DB | 0 | Redis database index |
| REDIS_COUNTER_KEY | visits | Counter key |

Only placeholder/non-sensitive lab settings belong in `.env.example`. Keep `.env` local. Do not change Redis host/port unless the corresponding dependency configuration is changed.

## Operations

```bash
docker compose logs --tail=50
docker compose logs -f api
# Ctrl+C exits log following without stopping services.
docker compose stop redis
curl -i http://127.0.0.1:8080/health
docker compose start redis
# Wait until both services are healthy.
docker compose ps
curl -i http://127.0.0.1:8080/health
docker compose restart
# Wait for health checks again before making requests.
docker compose ps
docker compose down
# Named volume remains; use up to restore the deployment.
docker compose up -d --wait --wait-timeout 90
```

Never use `docker compose down -v` unless deliberately deleting the lab counter.

## Testing and evidence

Run against a dedicated local project with no concurrent client traffic. The script stops and recreates this project's containers, retains its named volume, and adds three synthetic visits.

```bash
bash scripts/smoke-test.sh
```

The script writes actual PASS/FAIL/SKIP results to `evidence/logs/smoke-test.txt`, and exits nonzero on failure. Initialize Git first to include TC-14. Review logs before publication. Optional mock-based application tests (require pinned packages in a separate local virtual environment):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m unittest discover -s tests -v
```

See [test procedure and results](docs/test-results.md), [runbook](docs/troubleshooting.md), [requirements traceability](docs/requirements.md), and [evidence guide](evidence/README.md).

### Verified local deployment (2026-12-14)

| Check | Observed result |
|---|---|
| Integration suite | 15/15 passed; 0 failures, 0 skips |
| Mock-based unit suite | 6/6 passed in 0.068 s |
| Compose services | API and Redis healthy |
| API endpoints | `/`, `/health`, `/visits` returned HTTP 200 |
| Redis failure and recovery | Controlled HTTP 503 during outage; API recovered with count intact |
| Persistence | Count retained after restart and container recreation; AOF enabled |
| Runtime security | API UID 10001; Redis no host port bindings; `.env` ignored and untracked |
| Synthetic visit count | 3 before final integration run; 6 afterward |

Results are based on the local Ubuntu 26.04.1 LTS execution output (Docker 29.10.1, Compose v5.8.1). See [recorded test results](docs/test-results.md) for the complete case-by-case report. Original execution logs belong under `evidence/logs/`; screenshots are optional. Publication and portal submission are not yet verified.

## Security and known limitations

- API executes with UID/GID 10001, drops Linux capabilities, disables privilege escalation and binds its published port to loopback only.
- Redis is isolated at the Compose network layer; this is not authentication or encryption. Anyone with privileged Docker access can inspect the environment. Do not use this lab unchanged for internet-facing production.
- The API has no authentication, TLS, rate limiting, high availability, backups or distributed tracing. Only synthetic traffic is intended.
- Health checks report readiness; Docker does not automatically restart a container just because its health check fails. The API reconnects on later requests after Redis returns.
- AOF with `everysec` can lose approximately the most recent second of writes in a crash. Normal stop/restart and recreation are tested separately from crash durability. A failed increment response can be ambiguous if Redis applied the write but the reply was lost; there is no idempotency key.
- Direct Python dependencies are pinned. Image tags and transitive package versions are not immutable locks, and no vulnerability scan is claimed. Review versions and pin image digests/complete dependency locks for stricter production reproducibility.

## Repository structure

```text
src/                  Application source
Dockerfile            Non-root application image
compose.yaml          API, Redis, network, health and volume definitions
requirements.txt      Pinned direct Python dependencies
.env.example          Environment configuration template
.dockerignore          Docker build exclusions
.gitignore             Git exclusions
scripts/              Repeatable integration verification
tests/                Mock-based application unit tests
docs/                 Architecture, requirements, test notes and runbook
evidence/             Sanitized logs and screenshot guidance
```

## References and attribution

The assignment is based on the Devatrix Week 2 brief, pages 1–2. The code is a reference implementation prepared with AI assistance; review, understand, adapt and test it yourself, and disclose assistance as required by the program's originality policy. Do not submit it as independently authored work if that would violate program rules. No external dataset or copied tutorial code is included.

- [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Docker Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/)
- [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/)
- [Docker Compose up](https://docs.docker.com/reference/cli/docker/compose/up/)
- [Redis persistence](https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/)
- [Flask 3.1.3](https://pypi.org/project/Flask/3.1.3/), [redis-py 6.4.0](https://pypi.org/project/redis/6.4.0/), [Gunicorn](https://pypi.org/project/gunicorn/)
