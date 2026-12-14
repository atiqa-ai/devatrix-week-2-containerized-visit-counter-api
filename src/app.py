"""Small REST API for a synthetic visit counter."""
import os

from flask import Flask, jsonify
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry


def create_app(client=None):
    app = Flask(__name__)
    counter_key = os.getenv("REDIS_COUNTER_KEY", "visits")
    if client is None:
        client = Redis(
            host=os.getenv("REDIS_HOST", "redis"),
            port=int(os.getenv("REDIS_PORT", "6379")),
            db=int(os.getenv("REDIS_DB", "0")),
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
            retry=Retry(NoBackoff(), 0),
        )

    @app.get("/")
    def index():
        return jsonify(service="visit-counter", endpoints=["/health", "/visits"])

    @app.get("/health")
    def health():
        try:
            client.ping()
        except RedisError:
            return jsonify(status="unhealthy", redis="unavailable"), 503
        return jsonify(status="healthy", redis="connected")

    @app.get("/visits")
    def read_visits():
        try:
            return jsonify(visits=int(client.get(counter_key) or 0))
        except (RedisError, ValueError):
            return jsonify(error="counter unavailable"), 503

    @app.post("/visits")
    def increment_visits():
        try:
            return jsonify(visits=client.incr(counter_key))
        except RedisError:
            return jsonify(error="counter unavailable"), 503

    return app


app = create_app()
