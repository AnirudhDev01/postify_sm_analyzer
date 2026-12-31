import hashlib
import json
from typing import Optional, Dict, Any
import redis
from postify.config import settings

class RedisCache:
    def __init__(self, url: str = settings.REDIS_URL, ttl: int = settings.REDIS_TTL_SECONDS):
        self.ttl = ttl
        self.client: Optional[redis.Redis] = None
        try:
            self.client = redis.from_url(url, decode_responses=True, socket_connect_timeout=2)
            self.client.ping()
        except Exception:
            self.client = None  # Graceful degradation if Redis is not running

    @staticmethod
    def _make_key(post_content: str) -> str:
        normalized = " ".join(post_content.strip().lower().split())
        digest = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
        return f"reviewpulse:analysis:{digest}"

    def get(self, post_content: str) -> Optional[Dict[str, Any]]:
        if not self.client:
            return None
        try:
            data = self.client.get(self._make_key(post_content))
            return json.loads(data) if data else None
        except Exception:
            return None

    def set(self, post_content: str, result: Dict[str, Any]) -> None:
        if not self.client:
            return
        try:
            self.client.setex(self._make_key(post_content), self.ttl, json.dumps(result))
        except Exception:
            pass

cache = RedisCache()