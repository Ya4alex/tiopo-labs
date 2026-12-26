"""Unit-тесты VacancyRepository на stub conn/cursor (лондонский вариант)."""

from repositories.vacancies import VacancyRepository
from support.stubs import StubConn, StubCursor


class TestList:
    def test_list_no_filters(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1}])
        repo = VacancyRepository(StubConn(cur))

        # Act
        out = repo.list()

        # Assert
        assert out == [{"id": 1}]
        sql, params = cur.last_sql(), cur.last_params()
        assert "FROM vacancies" in sql and "LEFT JOIN vacancy_skills" in sql
        assert "ORDER BY v.published_at DESC" in sql
        assert params == {"city": None, "skill": None, "title": None,
                          "smin": None, "smax": None,
                          "limit": 50, "offset": 0}

    def test_list_passes_filters(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = VacancyRepository(StubConn(cur))

        # Act
        repo.list(city_id=1, skill_id=2, title="dev",
                  salary_min=50_000, salary_max=300_000,
                  limit=10, offset=20)

        # Assert
        sql, params = cur.last_sql(), cur.last_params()
        # фильтр по зарплате — пересечение вилок
        assert "v.salary_to >= %(smin)s" in sql
        assert "v.salary_from <= %(smax)s" in sql
        assert params == {"city": 1, "skill": 2, "title": "dev",
                          "smin": 50_000, "smax": 300_000,
                          "limit": 10, "offset": 20}


class TestGet:
    def test_get_found_returns_row_with_skills(self):
        # Arrange: get выполняет два запроса — строка + навыки
        cur_row = StubCursor(fetchone={"id": 5, "title": "Dev"})
        cur_skills = StubCursor(fetchall=[{"skill_id": 1},
                                          {"skill_id": 2}])
        repo = VacancyRepository(StubConn(cur_row, cur_skills))

        # Act
        out = repo.get(5)

        # Assert
        assert out["id"] == 5 and out["skill_ids"] == [1, 2]
        assert "vacancy_skills" in cur_skills.last_sql()
        assert cur_skills.last_params() == (5,)

    def test_get_found_no_skills(self):
        # Arrange
        cur_row = StubCursor(fetchone={"id": 5})
        cur_skills = StubCursor(fetchall=[])
        repo = VacancyRepository(StubConn(cur_row, cur_skills))

        # Act
        out = repo.get(5)

        # Assert
        assert out["skill_ids"] == []

    def test_get_missing_none_no_second_query(self):
        # Arrange
        conn = StubConn(StubCursor(fetchone=None),
                        StubCursor(fetchall=[{"skill_id": 1}]))
        repo = VacancyRepository(conn)

        # Act
        out = repo.get(9)

        # Assert
        assert out is None
        assert len(conn.unused()) == 1  # второй запрос не выполнялся


class TestCreate:
    def test_create_returns_id(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 9})
        repo = VacancyRepository(StubConn(cur))

        # Act
        vid = repo.create(7, 1, "Dev", "desc", 100_000, 200_000, "full", 3)

        # Assert
        assert vid == 9
        assert "INSERT INTO vacancies" in cur.last_sql()
        assert cur.last_params() == (7, 1, "Dev", "desc", 100_000,
                                     200_000, "full", 3)


class TestAddSkill:
    def test_add_skill_insert(self):
        # Arrange
        cur = StubCursor()
        repo = VacancyRepository(StubConn(cur))

        # Act
        repo.add_skill(9, 2)

        # Assert
        assert "INSERT INTO vacancy_skills" in cur.last_sql()
        assert cur.last_params() == (9, 2)


class TestDelete:
    def test_delete_without_owner(self):
        # Arrange
        cur = StubCursor(rowcount=1)
        repo = VacancyRepository(StubConn(cur))

        # Act
        n = repo.delete(5)

        # Assert
        assert n == 1
        assert cur.last_sql() == "DELETE FROM vacancies WHERE id = %s"
        assert cur.last_params() == (5,)

    def test_delete_with_owner_scope(self):
        # Arrange
        cur = StubCursor(rowcount=0)
        repo = VacancyRepository(StubConn(cur))

        # Act
        n = repo.delete(5, employer_id=7)

        # Assert
        assert n == 0
        assert "AND employer_id = %s" in cur.last_sql()
        assert cur.last_params() == (5, 7)
