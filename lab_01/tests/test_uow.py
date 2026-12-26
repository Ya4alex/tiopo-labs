"""Unit-тесты deps.UnitOfWork (лондонский вариант, mock conn)."""

from unittest.mock import Mock

from deps import UnitOfWork


class TestUnitOfWork:
    def test_all_repositories_share_conn(self):
        # Arrange / Act
        conn = Mock()
        uow = UnitOfWork(conn)

        # Assert: восемь репозиториев на одном и том же соединении
        for repo in (uow.users, uow.candidates, uow.employers,
                     uow.vacancies, uow.resumes, uow.responses,
                     uow.directories, uow.stats):
            assert repo._conn is conn

    def test_commit_delegates(self):
        # Arrange
        conn = Mock()
        uow = UnitOfWork(conn)

        # Act
        uow.commit()

        # Assert
        conn.commit.assert_called_once()
        conn.rollback.assert_not_called()

    def test_rollback_delegates(self):
        # Arrange
        conn = Mock()
        uow = UnitOfWork(conn)

        # Act
        uow.rollback()

        # Assert
        conn.rollback.assert_called_once()
        conn.commit.assert_not_called()
