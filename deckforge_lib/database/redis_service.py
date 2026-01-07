import redis
import json
from typing import Any, Optional

class RedisService:
    def __init__(self, host: str = 'localhost', port: int = 6379, db: int = 0, password: Optional[str] = None):
        self.client = redis.Redis(host=host, port=port, db=db, password=password, decode_responses=True)

    def set(self, key: str, value: Any, expire_seconds: Optional[int] = None):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        self.client.set(key, value, ex=expire_seconds)

    def get(self, key: str) -> Optional[Any]:
        value = self.client.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    def delete(self, key: str) -> int:
        return self.client.delete(key)

    def exists(self, key: str) -> bool:
        return self.client.exists(key) > 0

    def hset(self, name: str, key: str, value: Any):
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        self.client.hset(name, key, value)

    def hget(self, name: str, key: str) -> Optional[Any]:
        value = self.client.hget(name, key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None

    def close(self):
        self.client.close()
