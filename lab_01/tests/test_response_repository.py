from repositories.responses import ResponseRepository
from support.stubs import StubConn, StubCursor


class TestListForCandidate:
    def test_list_for_candidate_no_filter(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1}])
        repo = ResponseRepository(StubConn(cur))

        # Act
        out = repo.list_for_candidate(10)

        # Assert
        assert out == [{"id": 1}]
        sql = cur.last_sql()
        assert "JOIN resumes" in sql and "JOIN candidates" in sql
        assert "c.user_id = %s" in sql
        assert cur.last_params() == (10, None, None)

    def test_list_for_candidate_filtered(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = ResponseRepository(StubConn(cur))

        # Act
        repo.list_for_candidate(10, vacancy_id=3)

        # Assert
        assert cur.last_params() == (10, 3, 3)


class TestListAll:
    def test_list_all_no_filter(self):
        # Arrange
        cur = StubCursor(fetchall=[{"id": 1}, {"id": 2}])
        repo = ResponseRepository(StubConn(cur))

        # Act
        out = repo.list_all()

        # Assert
        assert len(out) == 2
        assert "ORDER BY r.responded_at DESC" in cur.last_sql()
        assert cur.last_params() == (None, None, 500)

    def test_list_all_filtered(self):
        # Arrange
        cur = StubCursor(fetchall=[])
        repo = ResponseRepository(StubConn(cur))

        # Act
        repo.list_all(vacancy_id=3, limit=10)

        # Assert
        assert cur.last_params() == (3, 3, 10)


class TestCreate:
    def test_create_returns_id(self):
        # Arrange
        cur = StubCursor(fetchone={"id": 11})
        repo = ResponseRepository(StubConn(cur))

        # Act
        rid = repo.create(1, 2)

        # Assert
        assert rid == 11
        assert "INSERT INTO responses" in cur.last_sql()
        assert "RETURNING id" in cur.last_sql()
        assert cur.last_params() == (1, 2)


class TestUpdateStatus:
    def test_update_status_rowcount_one(self):
        # Arrange
        cur = StubCursor(rowcount=1)
        repo = ResponseRepository(StubConn(cur))

        # Act
        n = repo.update_status(7, "invited")

        # Assert
        assert n == 1
        assert cur.last_sql() == \
            "UPDATE responses SET status = %s WHERE id = %s"
        assert cur.last_params() == ("invited", 7)

    def test_update_status_rowcount_zero(self):
        # Arrange
        cur = StubCursor(rowcount=0)
        repo = ResponseRepository(StubConn(cur))

        # Act / Assert
        assert repo.update_status(999, "viewed") == 0
