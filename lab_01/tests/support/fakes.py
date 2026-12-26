"""In-memory двойник redis-клиента для «классических» тестов.

Двойник стоит строго на внешней (out-of-process) границе: подменяется
клиент Redis, а CacheClient — настоящий. Реализует подмножество
интерфейса redis.Redis, используемое CacheClient.
"""

from fnmatch import fnmatch


class FakeRedis:
    def __init__(self):
        self._data = {}

    def get(self, key):
        return self._data.get(key)

    def set(self, key, value, ex=None):
        self._data[key] = value
        return True

    def scan_iter(self, pattern):
        return iter([k for k in self._data if fnmatch(k, pattern)])

    def delete(self, *keys):
        deleted = 0
        for key in keys:
            if key in self._data:
                del self._data[key]
                deleted += 1
        return deleted

    def ping(self):
        return True
