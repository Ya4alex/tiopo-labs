"""Unit-тесты AuthService: register/login (лондонский вариант, Mock uow)."""

import jwt
import psycopg.errors
import pytest

import config
import security
from errors import ConflictError, UnauthorizedError
from services.auth import AuthService
from support.builders import RegisterDataBuilder


class TestRegisterLondon:
    def test_register_candidate_default_profile(self, uow):
        # Arrange
        uow.users.create.return_value = 42
        svc = AuthService(uow)

        # Act
        out = svc.register("a@b.c", "secret1", "Иван Иванов", "candidate")

        # Assert
        uow.users.create.assert_called_once()
        email, pw_hash, full_name, role = uow.users.create.call_args.args
        assert (email, full_name, role) == ("a@b.c", "Иван Иванов", "candidate")
        assert pw_hash != "secret1" and "$" in pw_hash
        uow.candidates.create.assert_called_once_with(42, "1990-01-01", "male")
        uow.employers.create.assert_not_called()
        uow.commit.assert_called_once()
        uow.rollback.assert_not_called()
        assert out["role"] == "candidate"

    def test_register_candidate_explicit_profile(self, uow):
        # Arrange
        uow.users.create.return_value = 42
        svc = AuthService(uow)

        # Act
        svc.register("a@b.c", "secret1", "Иван", "candidate",
                     birth_date="1985-05-05", gender="female")

        # Assert
        uow.candidates.create.assert_called_once_with(42, "1985-05-05", "female")

    def test_register_employer_default_profile(self, uow):
        # Arrange
        uow.users.create.return_value = 7
        svc = AuthService(uow)

        # Act
        svc.register("boss@corp.ru", "secret1", "Пётр Петров", "employer")

        # Assert
        uow.employers.create.assert_called_once_with(7, "Пётр Петров", 1)
        uow.candidates.create.assert_not_called()

    def test_register_employer_explicit_profile(self, uow):
        # Arrange
        uow.users.create.return_value = 7
        svc = AuthService(uow)

        # Act
        svc.register("boss@corp.ru", "secret1", "Пётр", "employer",
                     company_name="ООО Ромашка", city_id=5)

        # Assert
        uow.employers.create.assert_called_once_with(7, "ООО Ромашка", 5)

    def test_register_analyst_no_profile(self, uow):
        # Arrange
        uow.users.create.return_value = 3
        svc = AuthService(uow)

        # Act
        svc.register(**RegisterDataBuilder().with_role("analyst")
                     .with_email("an@b.c").build())

        # Assert
        uow.candidates.create.assert_not_called()
        uow.employers.create.assert_not_called()
        uow.commit.assert_called_once()

    def test_register_duplicate_email_conflict(self, uow):
        # Arrange
        uow.users.create.side_effect = psycopg.errors.UniqueViolation("dup")
        svc = AuthService(uow)

        # Act / Assert
        with pytest.raises(ConflictError) as exc:
            svc.register("dup@b.c", "secret1", "Иван", "candidate")
        assert exc.value.status_code == 409
        uow.rollback.assert_called_once()
        uow.commit.assert_not_called()
        uow.candidates.create.assert_not_called()

    def test_register_token_contains_sub_and_role(self, uow):
        # Arrange
        uow.users.create.return_value = 42
        svc = AuthService(uow)

        # Act
        out = svc.register("a@b.c", "secret1", "Иван", "candidate")

        # Assert
        payload = jwt.decode(out["access_token"], config.JWT_SECRET,
                             algorithms=["HS256"])
        assert payload["sub"] == "42"
        assert payload["role"] == "candidate"


class TestLoginLondon:
    def test_login_success(self, uow):
        # Arrange
        uow.users.find_by_email.return_value = {
            "id": 42, "password_hash": security.hash_password("secret1"),
            "role": "analyst"}
        svc = AuthService(uow)

        # Act
        out = svc.login("a@b.c", "secret1")

        # Assert
        assert out["role"] == "analyst"
        payload = jwt.decode(out["access_token"], config.JWT_SECRET,
                             algorithms=["HS256"])
        assert payload["sub"] == "42"

    def test_login_unknown_email_unauthorized(self, uow):
        # Arrange
        uow.users.find_by_email.return_value = None
        svc = AuthService(uow)

        # Act / Assert
        with pytest.raises(UnauthorizedError) as exc:
            svc.login("nobody@b.c", "secret1")
        assert exc.value.status_code == 401

    def test_login_wrong_password_unauthorized(self, uow):
        # Arrange
        uow.users.find_by_email.return_value = {
            "id": 42, "password_hash": security.hash_password("secret1"),
            "role": "candidate"}
        svc = AuthService(uow)

        # Act / Assert
        with pytest.raises(UnauthorizedError) as exc:
            svc.login("a@b.c", "wrong-password")
        assert exc.value.message == "Неверный email или пароль"
