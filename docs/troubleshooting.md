# Operations and troubleshooting runbook

## Start and inspect

```bash
docker compose config --quiet
docker compose up -d --build --wait --wait-timeout 90
docker compose ps
docker compose logs --tail=50 api redis
curl -i http://127.0.0.1:8080/health
```

Use the configured host port if it differs from 8080. Do not publish raw logs or environment dumps until reviewed.

| Symptom | Inspect | Action |
|---|---|---|
| Docker daemon unavailable | `docker info` | On Ubuntu, check `sudo systemctl status docker`; start if appropriate |
| Docker socket permission denied | `id -nG` | Use an authorized Docker account; docker group grants root-equivalent privileges |
| Port already allocated | `ss -lnt` | Change APP_PORT in `.env`, then run Compose up |
| API image build fails | `docker compose build api` | Check internet, disk space, image/dependency availability |
| Redis unhealthy | `docker compose logs redis` | Verify AOF, disk space, mount and `docker compose exec -T redis redis-cli ping` |
| API health 503 | `docker compose ps` and Redis logs | Restore Redis, verify service name/port and network |
| API not reachable | `docker compose port api 5000` | Use correct host port and localhost on the Docker host |
| Counter resets | `docker volume ls` | Check project name, volume and AOF config; do not delete volumes |
| Git tracks `.env` | `git ls-files .env` | Remove from index with `git rm --cached .env`; rotate any leaked secrets and review history |

## Controlled outage and recovery

```bash
docker compose stop redis
curl -i http://127.0.0.1:8080/health
curl -i http://127.0.0.1:8080/visits
docker compose start redis
docker compose ps
# Wait until health checks pass; repeat the status command if needed.
curl -i http://127.0.0.1:8080/health
```

Expected: 503 during outage, 200 after recovery. If the API remains unhealthy, check Redis ping and configuration first. Avoid unnecessary rebuilds.

## Persistence and shutdown

Record `GET /visits`, run `docker compose restart`, wait for both services healthy, and read again. To check recreation, run `docker compose down` and `docker compose up -d --wait --wait-timeout 90`, then read again. Expected count is unchanged. Normal shutdown is `docker compose down`. Never add `-v` during preservation tests.

## Nginx practice from page 2 of the brief

This optional-to-the-deployment practice is listed separately in the assignment. Use a different free port and a dedicated container name:

```bash
docker run -d --name devatrix-w2-nginx-practice -p 127.0.0.1:18081:80 nginx:alpine
curl -I http://127.0.0.1:18081
docker logs --tail=20 devatrix-w2-nginx-practice
docker stop devatrix-w2-nginx-practice
docker rm devatrix-w2-nginx-practice
docker compose build api
docker compose build api
```

Use an alternate port if 18081 is occupied. Capture actual output if the mentor expects practice evidence. The second API build exercises the small-image rebuild step; a cache hit is acceptable.
