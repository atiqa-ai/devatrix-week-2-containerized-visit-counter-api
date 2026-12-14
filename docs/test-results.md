# Test plan and results

**Environment:** Ubuntu 26.04.1 LTS; Docker Engine 29.10.1; Docker Compose v5.8.1. **Test date:** 2026-12-14 (PKT). **Status:** 15/15 integration tests and 6/6 mock-based unit tests passed on the local Ubuntu host, according to the supplied terminal output. The packaging workspace did not execute these Docker tests.

## Integration acceptance tests

| ID | Scenario | Expected result | Actual / status |
|---|---|---|---|
| TC-01 | Compose startup | Both healthy | Both containers healthy — PASS |
| TC-02 | GET root | HTTP 200 | HTTP 200 — PASS |
| TC-03 | GET health | HTTP 200, connected | HTTP 200, Redis connected — PASS |
| TC-04 | POST visits | Baseline + 1 | Count increased by one — PASS |
| TC-05 | Three total synthetic increments | Baseline + 3 | Count increased from 3 to 6 in final run — PASS |
| TC-06 | Stop Redis | Health HTTP 503 | HTTP 503 detected — PASS |
| TC-07 | GET/POST visits during outage | HTTP 503, fixed generic JSON | HTTP 503 and fixed generic JSON for GET/POST — PASS |
| TC-08 | Start Redis | Redis healthy again | Redis returned to healthy state — PASS |
| TC-09 | Recovery | API healthy, same count | API recovered and retained count — PASS |
| TC-10 | Restart both services | Same count | Count remained 6 — PASS |
| TC-11 | Compose down/up | Same count, named volume retained | Count remained 6 after down/up — PASS |
| TC-12 | Inspect API UID | 10001 (non-root) | UID 10001 — PASS |
| TC-13 | Inspect Redis network and ports | Internal network, no host bindings | No published port; internal backend — PASS |
| TC-14 | Check Git ignore | `.env` ignored and not tracked | `.env` ignored and untracked — PASS |
| TC-15 | Repeated health probes | Count unchanged | Count remained unchanged — PASS |

The tests must run with no other visit-writing clients. Each run adds three synthetic visits. Tests are fail-fast; unexecuted tests are not passes. If Git has not been initialized, TC-14 is skipped and must be rerun. A Redis outage is intentional and is reversed in a finally block after the outage checks. If the script stops unexpectedly, follow the runbook to restore service.

## Run and record

```bash
mkdir -p evidence/logs
{ docker --version; docker compose version; } | tee evidence/logs/environment.txt
bash scripts/smoke-test.sh
docker compose ps | tee evidence/logs/compose-status.txt
```

Optional unit tests: `python -m unittest discover -s tests -v` after installing requirements in a local venv. They mock Redis and do not prove networking or persistence.

## Recorded result summary

- Test date: 2026-12-14, Ubuntu local host; environment recorded at 22:06:23 PKT.
- Initial integration run: 14 passed, 0 failed, 1 skipped (TC-14 required Git initialization); count 0 → 3.
- Final integration run: 15 passed, 0 failed, 0 skipped; count 3 → 6.
- Unit suite: 6 passed, 0 failed; 0.068 seconds; Redis mocked.
- Total final test cases passed: 21 (15 integration + 6 unit); 100% of these cases passed.
- Both services healthy; all three GET endpoints returned HTTP 200. Redis AOF enabled; named volume retained; no Redis host port bindings.
- API image: 192 MB; Redis image: 58 MB (as reported by Compose).
- Initial build delayed by base-image download; successful subsequent build 118.4 s. Cached build 0.9 s.
- No failures reported in the final suites; initial Git-test skip resolved by `git init -b main`. These results do not establish production security or performance.

## Unit test results

| Test | Result |
|---|---|
| test_empty_count | PASS |
| test_health_does_not_write | PASS |
| test_increment | PASS |
| test_outage_is_sanitized | PASS |
| test_recovery | PASS |
| test_root | PASS |

## Evidence from the local host

- `evidence/logs/smoke-test-initial.txt` and `smoke-test.txt`: initial and final integration runs.
- `evidence/logs/unit-tests.txt`: mock-based unit suite.
- `evidence/logs/environment.txt`, `compose-status.txt`, `images.txt`: environment and deployment.
- `evidence/logs/api-endpoints.txt`, `security-validation.txt`, `persistence.txt`: API, security and storage checks.

The results above summarize user-supplied execution output; retain the original logs on the host. Nginx practice, fresh-clone verification and public submission have not been confirmed.

## Packaging checks

See `evidence/logs/package-validation.txt` for checks performed when the ZIP was assembled. These are static checks only unless explicitly identified otherwise.

## Nginx Container Practice

Executed on December 14, 2026.

| Validation | Actual result | Status |
|---|---|---|
| Image download | nginx:alpine | PASS |
| Container startup | Successful | PASS |
| Port mapping | 127.0.0.1:18081 -> 80 | PASS |
| HTTP response | HTTP 200 OK | PASS |
| Nginx version | 1.31.11 | PASS |
| Container logs | Request and worker logs verified | PASS |
| Container shutdown | Successful | PASS |
| Container removal | Successful | PASS |

Evidence: [Nginx practice logs](../evidence/logs/nginx-practice.txt).
