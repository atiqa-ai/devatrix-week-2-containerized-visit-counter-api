# Architecture and implementation decisions

## Components

| Component | Responsibility |
|---|---|
| Flask | JSON endpoints, counter read/write, dependency readiness |
| Gunicorn | WSGI server listening on all container interfaces at TCP 5000 |
| Redis | Atomic `INCR`, counter retrieval and append-only persistence |
| Compose | Deployment lifecycle, readiness checks, networks and volume |
| Host | Loopback port 8080 (configurable); CLI and synthetic test traffic |

## Request flow

A local client sends HTTP to `127.0.0.1:8080`; Docker forwards the request to API port 5000. The API resolves Redis by Compose service DNS on the internal backend. `POST /visits` uses Redis `INCR`, avoiding a non-atomic read-modify-write sequence. `GET /visits` reads the value; a missing key returns zero. `/health` pings Redis without altering data. Root returns metadata and is independent of Redis.

## Deployment lifecycle

1. Compose creates the frontend and internal backend networks and named `redis_data` volume.
2. Redis starts with AOF enabled and mounts `/data`.
3. `redis-cli ping` signals Redis health; the API starts only after this check succeeds.
4. Gunicorn serves Flask using two workers and two threads per worker. API health checks call `/health` through the container loopback.
5. On runtime Redis failure, bounded connection/read timeouts and disabled client retries prevent long retry loops; the API returns sanitized 503 responses. Once Redis returns, subsequent requests reconnect. Health recovers on a later successful probe.
6. A normal restart or `down` followed by `up` retains the named volume. `down -v` deletes it.

## Security boundaries

The frontend network allows published API access while the host mapping is loopback-only. Redis belongs exclusively to the internal backend network and has no published port. The API runs as UID/GID 10001 with all capabilities dropped and `no-new-privileges`. Redis uses its image's default runtime setup. The Docker build excludes Git history, local environment files and common key files; Git excludes local secrets. These controls reduce the local lab exposure; they are not production authentication, encryption or vulnerability certification.

## Design tradeoffs

The brief does not define HTTP method semantics, exact ports, WSGI server, or persistence mode. We chose separate GET/POST counter operations, port 8080 mapped to 5000, Gunicorn and AOF `everysec`. No cloud, CI/CD, monitoring stack or extra orchestration is needed. The API intentionally remains running when Redis is down so recovery can be demonstrated without rebuilding it. Direct packages are pinned, but base tags and transitive dependencies may change. The lab has no idempotency guarantees or production availability targets.
