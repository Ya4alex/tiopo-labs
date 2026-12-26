"""Unit-тесты StatsRepository и DirectoryRepository на stub conn/cursor
(лондонский вариант). Агрегаты get_salary_stats на живой схеме — ЛР2."""

from repositories.directories import DirectoryRepository
from repositories.stats import StatsRepository
from support.stubs import StubConn, StubCursor


class TestStatsRepository:
    def test_salary_stats_calls_function(self):
        # Arrange
        row = {"vacancies_count": 3, "avg_salary": "150000.00",
               "min_salary": 100_000, "max_salary": 200_000,
               "median_salary": "150000.00"}
        cur = StubCursor(fetchone=row)
        repo = StatsRepository(StubConn(cur))

        # Act
        out = repo.salary_stats(city_id=1, skill_id=2)

        # Assert
        assert out == row
        assert "get_salary_stats(%s, %s)" in cur.last_sql()
        assert cur.last_params() == (1, 2)

    def test_salary_stats_no_filters(self):
        # Arrange
        cur = StubCursor(fetchone={"vacancies_count": 0})
        repo = StatsRepository(StubConn(cur))

        # Act
        out = repo.salary_stats()

        # Assert
        assert out == {"vacancies_count": 0}
        assert cur.last_params() == (None, None)


class TestDirectoryRepository:
    def test_list_cities_no_query_plain_select(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1, "name": "Москва"}])
        repo = DirectoryRepository(StubConn(cur))

        # Act
        out = repo.list_cities()

        # Assert
        assert out[0]["name"] == "Москва"
        assert "ILIKE" not in cur.last_sql()
        assert cur.last_params() == (100,)

    def test_list_cities_query_ilike(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = DirectoryRepository(StubConn(cur))

        # Act
        repo.list_cities("мос", 10)

        # Assert
        assert "ILIKE %s" in cur.last_sql()
        assert cur.last_params() == ("%мос%", 10)

    def test_list_cities_empty_query_is_no_query(self):
        # Arrange: query="" — falsy, ветка «все города»
        cur = StubCursor(fetchall=[])
        repo = DirectoryRepository(StubConn(cur))

        # Act
        repo.list_cities("")

        # Assert
        assert "ILIKE" not in cur.last_sql()
        assert cur.last_params() == (100,)

    def test_list_skills_no_query(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1, "name": "Python"}])
        repo = DirectoryRepository(StubConn(cur))

        # Act
        out = repo.list_skills()

        # Assert
        assert out == [{"id": 1, "name": "Python"}]
        assert "ILIKE" not in cur.last_sql()
        assert cur.last_params() == (100,)

    def test_list_skills_query_ilike(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = DirectoryRepository(StubConn(cur))

        # Act
        repo.list_skills("py", 5)

        # Assert
        assert "ILIKE %s" in cur.last_sql()
        assert cur.last_params() == ("%py%", 5)
