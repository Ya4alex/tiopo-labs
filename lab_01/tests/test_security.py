"""Unit-тесты security.py — чистые функции, классический вариант
(без mock/stub)."""

import time

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

import config
import security


def _creds(token: str) -> HTTPAuthorizationCredentials:
    return HTTPAuthorizationCredentials(scheme="Bearer", credentials=token)


class TestHashPassword:
    def test_hash_password_random_salt_unique(self):
        # Arrange / Act
        h1 = security.hash_password("secret1")
        h2 = security.hash_password("secret1")

        # Assert: формат iterations$salt$digest, соли разные
        it1, salt1, digest1 = h1.split("$")
        it2, salt2, digest2 = h2.split("$")
        assert salt1 != salt2
        assert int(it1) == security.PBKDF2_ITERATIONS == 1  # monkeypatch
        assert len(bytes.fromhex(salt1)) == 16
        assert len(bytes.fromhex(digest1)) == 32

    def test_hash_password_fixed_salt_deterministic(self):
        # Arrange
        salt = b"\x01" * 16

        # Act / Assert
        assert security.hash_password("pw", salt) == \
            security.hash_password("pw", salt)

    def test_hash_password_stores_iterations(self):
        # Arrange / Act
        h = security.hash_password("pw", iterations=7)

        # Assert: число итераций сохраняется в первом поле
        assert h.split("$")[0] == "7"


class TestVerifyPassword:
    def test_verify_correct_password(self):
        # Arrange
        stored = security.hash_password("secret1")

        # Act / Assert
        assert security.verify_password("secret1", stored) is True

    def test_verify_wrong_password(self):
        # Arrange
        stored = security.hash_password("secret1")

        # Act / Assert
        assert security.verify_password("other", stored) is False

    def test_verify_reads_iterations_from_hash(self):
        # Arrange: хэш посчитан с 3 итерациями — verify берёт их из хэша,
        # а не из текущего PBKDF2_ITERATIONS (=1 под monkeypatch)
        stored = security.hash_password("pw", iterations=3)

        # Act / Assert
        assert stored.split("$")[0] == "3"
        assert security.verify_password("pw", stored) is True

    def test_verify_malformed_stored_raises(self):
        # Arrange: в stored нет разделителя '$'
        # Act / Assert
        with pytest.raises(ValueError):
            security.verify_password("pw", "no-delimiter")


class TestCreateToken:
    def test_create_token_roundtrip(self):
        # Arrange / Act
        token = security.create_token(42, "employer")

        # Assert
        payload = jwt.decode(token, config.JWT_SECRET, algorithms=["HS256"])
        assert payload["sub"] == "42"  # sub приводится к строке
        assert payload["role"] == "employer"
        assert payload["exp"] - payload["iat"] == config.JWT_TTL_SECONDS


class TestCurrentUser:
    def test_no_credentials_guest(self):
        # Arrange / Act
        user = security.current_user(None)

        # Assert
        assert user == {"id": None, "role": "guest"}

    def test_valid_token_payload(self):
        # Arrange
        token = security.create_token(42, "candidate")

        # Act
        user = security.current_user(_creds(token))

        # Assert
        assert user["sub"] == "42" and user["role"] == "candidate"

    def test_garbage_token_401(self):
        # Arrange / Act / Assert
        with pytest.raises(HTTPException) as exc:
            security.current_user(_creds("not-a-jwt"))
        assert exc.value.status_code == 401

    def test_wrong_secret_401(self):
        # Arrange: токен подписан другим секретом
        token = jwt.encode({"sub": "1", "role": "admin",
                            "exp": int(time.time()) + 60},
                           "another-secret", algorithm="HS256")

        # Act / Assert
        with pytest.raises(HTTPException) as exc:
            security.current_user(_creds(token))
        assert exc.value.status_code == 401

    def test_expired_token_401(self):
        # Arrange: exp в прошлом
        token = jwt.encode({"sub": "1", "role": "admin",
                            "iat": int(time.time()) - 200,
                            "exp": int(time.time()) - 100},
                           config.JWT_SECRET, algorithm="HS256")

        # Act / Assert
        with pytest.raises(HTTPException) as exc:
            security.current_user(_creds(token))
        assert exc.value.status_code == 401


class TestRequireRoles:
    def test_allowed_role_returns_user(self):
        # Arrange
        checker = security.require_roles("candidate", "admin")
        user = {"sub": "1", "role": "admin"}

        # Act / Assert
        assert checker(user) is user

    def test_forbidden_role_403(self):
        # Arrange
        checker = security.require_roles("employer", "admin")
        user = {"sub": "1", "role": "candidate"}

        # Act / Assert
        with pytest.raises(HTTPException) as exc:
            checker(user)
        assert exc.value.status_code == 403

    def test_guest_forbidden(self):
        # Arrange: гостевой dict от current_user
        checker = security.require_roles("candidate")
        guest = security.current_user(None)

        # Act / Assert
        with pytest.raises(HTTPException) as exc:
            checker(guest)
        assert exc.value.status_code == 403
