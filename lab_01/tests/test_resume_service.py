import pytest

from errors import ForbiddenError, NotFoundError
from services.resumes import ResumeService
from support import mothers as m


class TestListLondon:
    def test_list_delegates_filters(self, uow):
        # Arrange
        uow.resumes.list.return_value = [m.resume_row()]
        svc = ResumeService(uow)

        # Act
        out = svc.list(city_id=1, skill_id=2, salary_min=50_000,
                       salary_max=200_000, limit=10, offset=5)

        # Assert
        uow.resumes.list.assert_called_once_with(
            city_id=1, skill_id=2, salary_min=50_000,
            salary_max=200_000, limit=10, offset=5)
        assert out == [m.resume_row()]

    def test_list_repo_error_propagates(self, uow):
        # Arrange
        uow.resumes.list.side_effect = RuntimeError("db down")
        svc = ResumeService(uow)

        # Act / Assert
        with pytest.raises(RuntimeError):
            svc.list()


class TestCreateLondon:
    def test_create_success_binds_skills(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.create.return_value = 11
        svc = ResumeService(uow)

        # Act
        out = svc.create(m.candidate_user("10"), city_id=1, title="Python dev",
                         desired_salary=150_000, experience_years=3,
                         skill_ids=[1, 2])

        # Assert
        uow.candidates.find_by_user.assert_called_once_with("10")
        uow.resumes.create.assert_called_once_with(5, 1, "Python dev",
                                                   150_000, 3)
        calls = [c.args for c in uow.resumes.add_skill.call_args_list]
        assert calls == [(11, 1), (11, 2)]
        uow.commit.assert_called_once()
        assert out == {"id": 11}

    def test_create_empty_skills(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile()
        uow.resumes.create.return_value = 11
        svc = ResumeService(uow)

        # Act
        svc.create(m.candidate_user(), city_id=1, title="t",
                   desired_salary=1, experience_years=0, skill_ids=[])

        # Assert
        uow.resumes.add_skill.assert_not_called()

    def test_create_no_candidate_profile_forbidden(self, uow):
        # Arrange: ожидаемое поведение — ForbiddenError
        # (дефект исправлен: ранее был TypeError)
        uow.candidates.find_by_user.return_value = None
        svc = ResumeService(uow)

        # Act / Assert
        with pytest.raises(ForbiddenError):
            svc.create(m.candidate_user(), city_id=1, title="t",
                       desired_salary=1, experience_years=0, skill_ids=[])
        uow.resumes.create.assert_not_called()
        uow.commit.assert_not_called()


class TestDeleteLondon:
    def test_delete_admin_unconditional(self, uow):
        # Arrange
        uow.resumes.delete.return_value = 1
        svc = ResumeService(uow)

        # Act
        svc.delete(m.admin_user(), resume_id=5)

        # Assert
        uow.resumes.delete.assert_called_once_with(5)
        uow.commit.assert_called_once()

    def test_delete_candidate_own(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.delete.return_value = 1
        svc = ResumeService(uow)

        # Act
        svc.delete(m.candidate_user("10"), resume_id=9)

        # Assert
        uow.resumes.delete.assert_called_once_with(9, 5)

    def test_delete_no_profile_not_found(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = None
        uow.resumes.delete.return_value = 0
        svc = ResumeService(uow)

        # Act / Assert
        with pytest.raises(NotFoundError):
            svc.delete(m.candidate_user("10"), resume_id=9)
        uow.resumes.delete.assert_called_once_with(9, -1)
        uow.rollback.assert_called_once()

    def test_delete_foreign_not_found(self, uow):
        # Arrange
        uow.candidates.find_by_user.return_value = m.candidate_profile(5)
        uow.resumes.delete.return_value = 0
        svc = ResumeService(uow)

        # Act / Assert
        with pytest.raises(NotFoundError):
            svc.delete(m.candidate_user("10"), resume_id=9)
        uow.rollback.assert_called_once()
