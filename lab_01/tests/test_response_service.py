"""Unit-тесты ResponseService (лондонский вариант, Mock uow)."""

import psycopg.errors
import pytest

from errors import ConflictError, ForbiddenError, NotFoundError
from services.responses import ResponseService
from support import mothers as m
from support.builders import UserBuilder


class TestListLondon:
    def test_list_candidate_scoped(self, uow):
        # Arrange
        uow.responses.list_for_candidate.return_value = [m.response_row()]
        svc = ResponseService(uow)

        # Act
        out = svc.list(UserBuilder().with_sub("10").with_role("candidate")
                       .build(), vacancy_id=3)

        # Assert
        uow.responses.list_for_candidate.assert_called_once_with("10", 3)
        uow.responses.list_all.assert_not_called()
        assert len(out) == 1

    def test_list_employer_all(self, uow):
        # Arrange
        uow.responses.list_all.return_value = []
        svc = ResponseService(uow)

        # Act
        out = svc.list(m.employer_user("20"), vacancy_id=3)

        # Assert
        uow.responses.list_all.assert_called_once_with(3)
        uow.responses.list_for_candidate.assert_not_called()
        assert out == []


class TestCreateLondon:
    def test_create_own_resume(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.is_owned_by.return_value = True
        uow.responses.create.return_value = 11
        svc = ResponseService(uow)

        # Act
        out = svc.create(m.candidate_user("10"), vacancy_id=1, resume_id=2)

        # Assert
        uow.resumes.is_owned_by.assert_called_once_with(2, 5)
        uow.responses.create.assert_called_once_with(1, 2)
        uow.commit.assert_called_once()
        assert out == {"id": 11}

    def test_create_foreign_resume_forbidden(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.is_owned_by.return_value = False
        svc = ResponseService(uow)

        # Act / Assert
        with pytest.raises(ForbiddenError) as exc:
            svc.create(m.candidate_user("10"), vacancy_id=1, resume_id=2)
        assert exc.value.status_code == 403
        uow.responses.create.assert_not_called()
        uow.commit.assert_not_called()

    def test_create_no_profile_forbidden(self, uow):
        # Arrange: ожидаемое поведение — ForbiddenError
        # (дефект исправлен: ранее был TypeError)
        uow.candidates.find_by_user.return_value = None
        svc = ResponseService(uow)

        # Act / Assert
        with pytest.raises(ForbiddenError):
            svc.create(m.candidate_user("10"), vacancy_id=1, resume_id=2)
        uow.responses.create.assert_not_called()

    def test_create_duplicate_conflict(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.is_owned_by.return_value = True
        uow.responses.create.side_effect = psycopg.errors.UniqueViolation(
            "responses_vacancy_id_resume_id_key")
        svc = ResponseService(uow)

        # Act / Assert
        with pytest.raises(ConflictError) as exc:
            svc.create(m.candidate_user("10"), vacancy_id=1, resume_id=2)
        assert exc.value.status_code == 409
        uow.rollback.assert_called_once()
        uow.commit.assert_not_called()


class TestUpdateStatusLondon:
    def test_update_status_success(self, uow):
        # Arrange
        uow.responses.update_status.return_value = 1
        svc = ResponseService(uow)

        # Act
        out = svc.update_status(7, "viewed")

        # Assert
        uow.responses.update_status.assert_called_once_with(7, "viewed")
        uow.commit.assert_called_once()
        assert out == {"id": 7, "status": "viewed"}

    def test_update_status_not_found(self, uow):
        # Arrange
        uow.responses.update_status.return_value = 0
        svc = ResponseService(uow)

        # Act / Assert
        with pytest.raises(NotFoundError):
            svc.update_status(7, "viewed")
        uow.rollback.assert_called_once()
