import json

import redis

import config


class CacheClient:
    def __init__(self, client):
        self._client = client

    def get_json(self, key: str):
        raw = self._client.get(key)
        return json.loads(raw) if raw is not None else None

    def set_json(self, key: str, value, ttl: int | None = None) -> None:
        self._client.set(key, json.dumps(value), ex=ttl or config.CACHE_TTL)

    def invalidate(self, pattern: str) -> int:
        keys = list(self._client.scan_iter(pattern))
        return self._client.delete(*keys) if keys else 0

    def ping(self) -> bool:
        try:
            return self._client.ping()
        except redis.RedisError:
            return False


def make_cache() -> CacheClient:
    return CacheClient(
        redis.Redis(
            host=config.REDIS_HOST,
            port=config.REDIS_PORT,
            decode_responses=True,
        )
    )
