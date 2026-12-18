"""Redis backed storage for browser sessions that have not signed in yet."""
import os
import re
from threading import RLock

from fastapi import HTTPException

try:
    import redis
except ModuleNotFoundError:  # Keep local development usable before requirements are installed.
    redis = None

SESSION_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,128}$")
SESSION_TTL_SECONDS = 60 * 60 * 24 * 30

class _MemoryClient:
    """Single-process development fallback; deployed environments should use Redis."""

    def __init__(self):
        self.hashes = {}
        self.sets = {}
        self.lock = RLock()

    def hgetall(self, key):
        with self.lock:
            return dict(self.hashes.get(key, {}))

    def hset(self, key, field, value):
        with self.lock:
            self.hashes.setdefault(key, {})[field] = str(value)

    def expire(self, key, _seconds):
        return True

    def hdel(self, key, field):
        with self.lock:
            self.hashes.get(key, {}).pop(field, None)

    def smembers(self, key):
        with self.lock:
            return set(self.sets.get(key, set()))

    def sadd(self, key, value):
        with self.lock:
            self.sets.setdefault(key, set()).add(str(value))

    def srem(self, key, value):
        with self.lock:
            self.sets.get(key, set()).discard(str(value))

    def delete(self, *keys):
        with self.lock:
            for key in keys:
                self.hashes.pop(key, None)
                self.sets.pop(key, None)


_memory_client = _MemoryClient()
_using_memory_fallback = redis is None
_client = (
    _memory_client
    if _using_memory_fallback
    else redis.Redis.from_url(
        os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1,
    )
)


def get_session_id(session_id: str | None) -> str:
    if not session_id or not SESSION_PATTERN.fullmatch(session_id):
        raise HTTPException(status_code=400, detail="A valid X-Session-Id header is required")
    return session_id


def _run(operation):
    global _client, _using_memory_fallback
    try:
        return operation()
    except (redis.RedisError if redis else OSError):
        # Anonymous cart state remains usable in a local, single-worker setup if Redis
        # has not been installed or started. Redis remains the primary shared store.
        _client = _memory_client
        _using_memory_fallback = True
        return operation()


def get_cart(session_id: str):
    return _run(lambda: _client.hgetall(f"guest:{session_id}:cart"))


def set_cart_quantity(session_id: str, product_id: int, quantity: int):
    def write():
        key = f"guest:{session_id}:cart"
        _client.hset(key, str(product_id), quantity)
        _client.expire(key, SESSION_TTL_SECONDS)
    _run(write)


def remove_cart_product(session_id: str, product_id: int):
    _run(lambda: _client.hdel(f"guest:{session_id}:cart", str(product_id)))


def clear_cart(session_id: str):
    _run(lambda: _client.delete(f"guest:{session_id}:cart"))


def get_wishlist(session_id: str):
    return _run(lambda: _client.smembers(f"guest:{session_id}:wishlist"))


def add_wishlist_product(session_id: str, product_id: int):
    def write():
        key = f"guest:{session_id}:wishlist"
        _client.sadd(key, product_id)
        _client.expire(key, SESSION_TTL_SECONDS)
    _run(write)


def remove_wishlist_product(session_id: str, product_id: int):
    _run(lambda: _client.srem(f"guest:{session_id}:wishlist", product_id))


def clear_guest_data(session_id: str):
    _run(lambda: _client.delete(f"guest:{session_id}:cart", f"guest:{session_id}:wishlist"))
