"""Thin Redis (Upstash) wrapper — JSON in/out, consistent TTL handling."""
import json

import redis.asyncio as redis

from app.core.config import settings

_client = redis.from_url(settings.REDIS_URL, decode_responses=True)


class Cache:
    async def get(self, key: str):
        raw = await _client.get(key)
        return json.loads(raw) if raw else None

    async def set(self, key: str, value, ttl_seconds: int = 900):
        await _client.set(key, json.dumps(value), ex=ttl_seconds)


cache = Cache()
