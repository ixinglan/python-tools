"""简单缓存：优先用 Redis，未配置时退回进程内字典（适合本地学习）。"""

import json
import time

from .config import settings

try:
    import redis  # 只有安装了 redis 扩展才可用
except ImportError:  # pragma: no cover
    redis = None


class Cache:
    """get/set/delete 小型缓存接口。"""

    def __init__(self) -> None:
        self._local: dict[str, tuple[float, str]] = {}
        self._redis = None
        if redis and settings.redis_url:
            self._redis = redis.Redis.from_url(settings.redis_url, decode_responses=True)

    def get(self, key: str) -> str | None:
        if self._redis is not None:
            try:
                return self._redis.get(key)
            except redis.RedisError:
                return None
        item = self._local.get(key)
        if item is None:
            return None
        expire_at, value = item
        if expire_at < time.time():
            self._local.pop(key, None)
            return None
        return value

    def set(self, key: str, value: str, ttl_seconds: int = 60) -> None:
        if self._redis is not None:
            try:
                self._redis.setex(key, ttl_seconds, value)
                return
            except redis.RedisError:
                pass
        self._local[key] = (time.time() + ttl_seconds, value)

    def delete(self, key: str) -> None:
        if self._redis is not None:
            try:
                self._redis.delete(key)
            except redis.RedisError:
                pass
        self._local.pop(key, None)

    def delete_prefix(self, prefix: str) -> None:
        """删除所有以 prefix 开头的缓存键（用于菜单权限变更后清缓存）。"""
        if self._redis is not None:
            try:
                for key in self._redis.scan_iter(match=f"{prefix}*"):
                    self._redis.delete(key)
            except redis.RedisError:
                pass
        for key in list(self._local):
            if key.startswith(prefix):
                self._local.pop(key, None)


# 全局缓存实例
cache = Cache()


def json_cache(key: str, ttl_seconds: int = 60):
    """装饰器：缓存函数返回的 JSON 数据。"""

    def decorator(func):
        def wrapper(*args, **kwargs):
            cached = cache.get(key)
            if cached is not None:
                return json.loads(cached)
            result = func(*args, **kwargs)
            cache.set(key, json.dumps(result, ensure_ascii=False), ttl_seconds)
            return result

        return wrapper

    return decorator
