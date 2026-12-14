# Evidence collection guide

Only publish real results from the running lab. The local Ubuntu host has reported passing runtime and unit suites. Keep the actual host-generated logs; the documentation update does not create or replace execution evidence.

## Recommended screenshots

| Name | What to capture |
|---|---|
| 01-compose-build.png | Successful API build |
| 02-healthy-services.png | `docker compose ps` with both services healthy |
| 03-api-endpoints.png | Root, health, increment/read responses |
| 04-redis-outage.png | Redis stopped and sanitized HTTP 503 |
| 05-redis-recovery.png | Redis/API healthy and HTTP 200 |
| 06-data-persistence.png | Matching counts before/after restart or recreation |
| 07-security-validation.png | API UID and Redis unpublished port/network checks |
| 08-test-results.png | Actual integration test summary |

Store screenshots under `screenshots/`. Sanitized actual logs are sufficient under the brief; screenshots are optional when suitable logs are included. The integration script writes to `logs/smoke-test.txt`. Review all images and logs for tokens, personal information, credentials or private paths before committing. Do not edit results to imply success.
