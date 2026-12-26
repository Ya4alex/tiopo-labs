"""Unit-тесты репозиториев users/candidates/employers на stub conn/cursor
(лондонский вариант): проверяем SQL и маппинг параметров/результата.
Поведение на реальной схеме (UNIQUE/CHECK/FK) — ЛР2."""

from repositories.users import (
    CandidateRepository,
    EmployerRepository,
    UserRepository,
)
from support.stubs import StubConn, StubCursor


class TestUserRepository:
    def test_find_by_email_found(self):
        # Arrange
        row = {"id": 1, "password_hash": "aa$bb", "role": "candidate"}
        cur = StubCursor(fetchone=row)
        repo = UserRepository(StubConn(cur))

        # Act
        out = repo.find_by_email("a@b.c")

        # Assert
        assert out == row
        assert "FROM users" in cur.last_sql()
        assert cur.last_params() == ("a@b.c",)

    def test_find_by_email_missing(self):
        # Arrange
        repo = UserRepository(StubConn(StubCursor(fetchone=None)))

        # Act
        out = repo.find_by_email("nobody@b.c")

        # Assert
        assert out is None

    def test_create_returns_id(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 42})
        repo = UserRepository(StubConn(cur))

        # Act
        uid = repo.create("a@b.c", "hh$hh", "Иван", "candidate")

        # Assert
        assert uid == 42
        assert "INSERT INTO users" in cur.last_sql()
        assert "RETURNING id" in cur.last_sql()
        assert cur.last_params() == ("a@b.c", "hh$hh", "Иван", "candidate")


class TestCandidateRepository:
    def test_find_by_user_found(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 5})
        repo = CandidateRepository(StubConn(cur))

        # Act
        out = repo.find_by_user(10)

        # Assert
        assert out == {"id": 5}
        assert "FROM candidates" in cur.last_sql()
        assert cur.last_params() == (10,)

    def test_find_by_user_missing(self):
        # Arrange
        repo = CandidateRepository(StubConn(StubCursor(fetchone=None)))

        # Act / Assert
        assert repo.find_by_user(10) is None

    def test_create_insert_params(self):
        # Arrange
        cur = StubCursor()
        repo = CandidateRepository(StubConn(cur))

        # Act
        repo.create(10, "1990-01-01", "male")

        # Assert
        assert "INSERT INTO candidates" in cur.last_sql()
        assert cur.last_params() == (10, "1990-01-01", "male")


class TestEmployerRepository:
    def test_find_by_user_found(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 7})
        repo = EmployerRepository(StubConn(cur))

        # Act / Assert
        assert repo.find_by_user(20) == {"id": 7}

    def test_find_by_user_missing(self):
        # Arrange
        repo = EmployerRepository(StubConn(StubCursor(fetchone=None)))

        # Act / Assert
        assert repo.find_by_user(20) is None

    def test_create_insert_params(self):
        # Arrange
        cur = StubCursor()
        repo = EmployerRepository(StubConn(cur))

        # Act
        repo.create(20, "ООО Ромашка", 1)

        # Assert
        assert "INSERT INTO employers" in cur.last_sql()
        assert cur.last_params() == (20, "ООО Ромашка", 1)
