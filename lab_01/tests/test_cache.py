"""Unit-тесты CacheClient: лондонский вариант на mock redis-клиенте
и классический — настоящий CacheClient на in-memory FakeRedis
(двойник строго на внешней границе)."""

import json
from unittest.mock import Mock

import pytest
import redis

import config
from cache import CacheClient
from support.fakes import FakeRedis


@pytest.fixture
def redis_client():
    return Mock()


@pytest.fixture
def cache_client(redis_client):
    return CacheClient(redis_client)


class TestGetJson:
    def test_get_json_existing(self, cache_client, redis_client):
        # Arrange
        redis_client.get.return_value = json.dumps({"a": 1})

        # Act
        out = cache_client.get_json("k")

        # Assert
        assert out == {"a": 1}
        redis_client.get.assert_called_once_with("k")

    def test_get_json_missing_none(self, cache_client, redis_client):
        # Arrange
        redis_client.get.return_value = None

        # Act / Assert
        assert cache_client.get_json("k") is None

    def test_get_json_invalid_json_raises(self, cache_client, redis_client):
        # Arrange: в кэше битое значение — ошибка не проглатывается
        redis_client.get.return_value = "{not json"

        # Act / Assert
        with pytest.raises(json.JSONDecodeError):
            cache_client.get_json("k")


class TestSetJson:
    def test_set_json_default_ttl(self, cache_client, redis_client):
        # Arrange / Act
        cache_client.set_json("k", {"a": 1})

        # Assert
        redis_client.set.assert_called_once_with(
            "k", json.dumps({"a": 1}), ex=config.CACHE_TTL)

    def test_set_json_explicit_ttl(self, cache_client, redis_client):
        # Arrange / Act
        cache_client.set_json("k", [1, 2], ttl=5)

        # Assert
        redis_client.set.assert_called_once_with(
            "k", json.dumps([1, 2]), ex=5)


class TestInvalidate:
    def test_invalidate_deletes_matched(self, cache_client, redis_client):
        # Arrange
        redis_client.scan_iter.return_value = iter(["stats:a", "stats:b"])
        redis_client.delete.return_value = 2

        # Act
        n = cache_client.invalidate("stats:*")

        # Assert
        assert n == 2
        redis_client.delete.assert_called_once_with("stats:a", "stats:b")

    def test_invalidate_no_keys_zero_no_delete(self, cache_client,
                                               redis_client):
        # Arrange
        redis_client.scan_iter.return_value = iter([])

        # Act
        n = cache_client.invalidate("stats:*")

        # Assert
        assert n == 0
        redis_client.delete.assert_not_called()


class TestPing:
    def test_ping_ok(self, cache_client, redis_client):
        # Arrange
        redis_client.ping.return_value = True

        # Act / Assert
        assert cache_client.ping() is True

    def test_ping_redis_error_false(self, cache_client, redis_client):
        # Arrange: ошибка проглатывается -> False
        redis_client.ping.side_effect = redis.RedisError("down")

        # Act / Assert
        assert cache_client.ping() is False


class TestCacheClassic:
    """Настоящий CacheClient на in-memory FakeRedis (двойник только на
    внешней границе). Сценарии проверяют наблюдаемое поведение."""

    def test_set_get_roundtrip(self, fake_redis):
        # Arrange
        client = CacheClient(fake_redis)

        # Act
        client.set_json("k", {"a": 1})

        # Assert
        assert client.get_json("k") == {"a": 1}
        assert fake_redis.get("k") == '{"a": 1}'  # хранится JSON-строка

    def test_get_missing_none(self, fake_redis):
        # Arrange
        client = CacheClient(fake_redis)

        # Act / Assert
        assert client.get_json("absent") is None

    def test_get_invalid_json_raises(self, fake_redis):
        # Arrange: в хранилище битое значение
        fake_redis.set("k", "{not json")
        client = CacheClient(fake_redis)

        # Act / Assert
        with pytest.raises(json.JSONDecodeError):
            client.get_json("k")

    def test_invalidate_glob_deletes_only_matched(self, fake_redis):
        # Arrange
        client = CacheClient(fake_redis)
        client.set_json("stats:a", 1)
        client.set_json("stats:b", 2)
        client.set_json("other:c", 3)

        # Act
        n = client.invalidate("stats:*")

        # Assert
        assert n == 2
        assert client.get_json("stats:a") is None
        assert client.get_json("stats:b") is None
        assert client.get_json("other:c") == 3

    def test_invalidate_no_keys_zero(self, fake_redis):
        # Arrange
        client = CacheClient(fake_redis)

        # Act / Assert
        assert client.invalidate("stats:*") == 0

    def test_ping_true(self, fake_redis):
        # Arrange
        client = CacheClient(fake_redis)

        # Act / Assert
        assert client.ping() is True
