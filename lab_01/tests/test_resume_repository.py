"""Unit-тесты ResumeRepository на stub conn/cursor (лондонский вариант)."""

from repositories.resumes import ResumeRepository
from support.stubs import StubConn, StubCursor


class TestList:
    def test_list_no_filters(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1}])
        repo = ResumeRepository(StubConn(cur))

        # Act
        out = repo.list()

        # Assert
        assert out == [{"id": 1}]
        sql = cur.last_sql()
        assert "FROM resumes" in sql and "LEFT JOIN resume_skills" in sql
        assert "ORDER BY r.published_at DESC" in sql
        assert cur.last_params() == {"city": None, "skill": None,
                                     "smin": None, "smax": None,
                                     "limit": 50, "offset": 0}

    def test_list_salary_range_inclusive(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = ResumeRepository(StubConn(cur))

        # Act
        repo.list(salary_min=100_000, salary_max=200_000, limit=5, offset=5)

        # Assert
        sql, params = cur.last_sql(), cur.last_params()
        # desired_salary внутри [min, max] (вложение, не overlap)
        assert "r.desired_salary >= %(smin)s" in sql
        assert "r.desired_salary <= %(smax)s" in sql
        assert params["smin"] == 100_000 and params["limit"] == 5 \
            and params["offset"] == 5


class TestCreate:
    def test_create_returns_id(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 11})
        repo = ResumeRepository(StubConn(cur))

        # Act
        rid = repo.create(5, 1, "Python dev", 150_000, 3)

        # Assert
        assert rid == 11
        assert "INSERT INTO resumes" in cur.last_sql()
        assert cur.last_params() == (5, 1, "Python dev", 150_000, 3)


class TestAddSkill:
    def test_add_skill_insert(self):
        # Arrange
        cur = StubCursor()
        repo = ResumeRepository(StubConn(cur))

        # Act
        repo.add_skill(11, 2)

        # Assert
        assert "INSERT INTO resume_skills" in cur.last_sql()
        assert cur.last_params() == (11, 2)


class TestIsOwnedBy:
    def test_is_owned_true(self):
        # Arrange
        repo = ResumeRepository(StubConn(StubCursor(fetchone={"?column?": 1})))

        # Act / Assert
        assert repo.is_owned_by(1, 5) is True

    def test_is_owned_false(self):
        # Arrange
        cur = StubCursor(fetchone=None)
        repo = ResumeRepository(StubConn(cur))

        # Act / Assert
        assert repo.is_owned_by(1, 5) is False
        assert cur.last_params() == (1, 5)


class TestDelete:
    def test_delete_without_owner(self):
        # Arrange
        cur = StubCursor(rowcount=1)
        repo = ResumeRepository(StubConn(cur))

        # Act
        n = repo.delete(5)

        # Assert
        assert n == 1
        assert cur.last_sql() == "DELETE FROM resumes WHERE id = %s"
        assert cur.last_params() == (5,)

    def test_delete_with_owner_scope(self):
        # Arrange
        cur = StubCursor(rowcount=0)
        repo = ResumeRepository(StubConn(cur))

        # Act
        n = repo.delete(5, candidate_id=5)

        # Assert
        assert n == 0
        assert "AND candidate_id = %s" in cur.last_sql()
        assert cur.last_params() == (5, 5)
