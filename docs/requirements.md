# Requirements traceability

Source: Devatrix DevOps Engineering & Cloud Infrastructure, Week 2: Containerize an Application, pages 1–2. IDs below are local tracking identifiers, not official grading codes. “Included” means a corresponding artifact exists. “Verified” indicates a successful build or test reported by the local host on 2026-12-14; it is not an independent audit.

| ID | Brief requirement | Implementation / verification | Status |
|---|---|---|---|
| R01 | Flask `/`, `/health`, `/visits` | `src/app.py`; TC-02–05 | Verified by runtime tests |
| R02 | Redis-backed counter | `src/app.py` atomic INCR; TC-04–05 | Verified by runtime tests |
| R03 | Environment settings | `compose.yaml`, `.env.example`, `src/app.py` | Included |
| R04 | Dockerfile with pinned dependencies | `Dockerfile`, `requirements.txt` | Build verified |
| R05 | Non-root runtime | `Dockerfile`; TC-12 | Verified by runtime tests |
| R06 | `.dockerignore` | Root file | Included |
| R07 | Bind container interface and document port | Gunicorn bind and README | Included |
| R08 | API and Redis in `compose.yaml` | Compose file; TC-01 | Verified by runtime tests |
| R09 | Private network, Redis not public | Internal backend; TC-13 | Verified by runtime tests |
| R10 | Health checks and readiness | Both health checks and service_healthy; TC-01 | Verified by runtime tests |
| R11 | Named volume | `redis_data` and AOF; TC-10–11 | Verified by runtime tests |
| R12 | `.env.example`, `.gitignore`, no secrets | Root files; TC-14 | TC-14 verified; review staged files before publishing |
| R13 | Healthy startup | TC-01–05 | Verified by runtime tests |
| R14 | Redis outage and recovery | TC-06–09 | Verified by runtime tests |
| R15 | Count preserved after restart | TC-10–11 | Verified by runtime tests |
| R16 | No secret disclosure during outage | Sanitized JSON; TC-07 | Verified by runtime tests |
| R17 | Compose up, logs, down instructions | README and runbook | Included |
| R18 | Runnable source/dependency list | `src/`, `requirements.txt` | Included |
| R19 | Problem, setup, sample outputs, limits | README | Included |
| R20 | Test notes and evidence | Test plan and evidence guide | Results recorded; local evidence collected, publication pending |
| R21 | Separate public GitHub repo | Submission guide | Pending user action |
| R22 | Submit link in Classwork | Submission guide | Pending user action |
| R23 | Free tools, synthetic data, attribution | README | Included; originality review required |
| P01 | Practice nginx port, logs, stop, rebuild image | Practice section in runbook | Pending user action |

## Acceptance gates

Build and health checks pass; all three endpoints satisfy their contract; Redis is unavailable externally; outage is handled without leaking internals; counter survives restart; evidence contains actual results; repository is public and separate; URL submitted. Runtime gates passed in the supplied output. Public repository, portal submission, originality review and Nginx practice remain unconfirmed. No official grade is asserted.
