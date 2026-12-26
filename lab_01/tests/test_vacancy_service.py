"""Unit-тесты VacancyService (лондонский вариант, Mock uow/cache)."""

import psycopg.errors
import pytest

from errors import ForbiddenError, NotFoundError, ValidationError
from services.vacancies import VacancyService
from support import mothers as m


class TestListLondon:
    def test_list_no_filters_delegates(self, uow, cache):
        # Arrange
        uow.vacancies.list.return_value = [m.vacancy_row()]
        svc = VacancyService(uow, cache)

        # Act
        out = svc.list()

        # Assert
        uow.vacancies.list.assert_called_once_with(
            city_id=None, skill_id=None, title=None,
            salary_min=None, salary_max=None, limit=50, offset=0)
        assert out == [m.vacancy_row()]

    def test_list_passes_filters_verbatim(self, uow, cache):
        # Arrange
        uow.vacancies.list.return_value = []
        svc = VacancyService(uow, cache)

        # Act
        svc.list(city_id=1, skill_id=2, title="dev",
                 salary_min=50_000, salary_max=300_000, limit=10, offset=20)

        # Assert
        uow.vacancies.list.assert_called_once_with(
            city_id=1, skill_id=2, title="dev",
            salary_min=50_000, salary_max=300_000, limit=10, offset=20)


class TestGetLondon:
    def test_get_found(self, uow, cache):
        # Arrange
        uow.vacancies.get.return_value = m.vacancy_row()
        svc = VacancyService(uow, cache)

        # Act
        out = svc.get(1)

        # Assert
        assert out["id"] == 1 and out["skill_ids"] == [1]

    def test_get_not_found(self, uow, cache):
        # Arrange
        uow.vacancies.get.return_value = None
        svc = VacancyService(uow, cache)

        # Act / Assert
        with pytest.raises(NotFoundError) as exc:
            svc.get(404)
        assert exc.value.status_code == 404


class TestCreateLondon:
    def test_create_success_binds_all_skills(self, uow, cache):
        # Arrange
        uow.employers.find_by_user.return_value = m.employer_profile(7)
        uow.vacancies.create.return_value = 9
        svc = VacancyService(uow, cache)
        user = m.employer_user("20")

        # Act
        out = svc.create(user, city_id=1, title="Dev", description=None,
                         salary_from=100_000, salary_to=200_000,
                         employment_type="full", experience_required=3,
                         skill_ids=[1, 2])

        # Assert
        uow.employers.find_by_user.assert_called_once_with("20")
        uow.vacancies.create.assert_called_once_with(
            7, 1, "Dev", None, 100_000, 200_000, "full", 3)
        calls = [c.args for c in uow.vacancies.add_skill.call_args_list]
        assert calls == [(9, 1), (9, 2)]
        uow.commit.assert_called_once()
        cache.invalidate.assert_called_once_with("stats:*")
        assert out == {"id": 9}

    def test_create_empty_skills_no_add_skill(self, uow, cache):
        # Arrange
        uow.employers.find_by_user.return_value = m.employer_profile()
        uow.vacancies.create.return_value = 9
        svc = VacancyService(uow, cache)

        # Act
        svc.create(m.employer_user(), city_id=1, title="Dev", description=None,
                   salary_from=1, salary_to=2, employment_type="full",
                   experience_required=0, skill_ids=[])

        # Assert
        uow.vacancies.add_skill.assert_not_called()

    def test_create_no_employer_profile_forbidden(self, uow, cache):
        # Arrange
        uow.employers.find_by_user.return_value = None
        svc = VacancyService(uow, cache)

        # Act / Assert
        with pytest.raises(ForbiddenError) as exc:
            svc.create(m.employer_user(), city_id=1, title="Dev",
                       description=None, salary_from=1, salary_to=2,
                       employment_type="full", experience_required=0,
                       skill_ids=[])
        assert exc.value.status_code == 403
        uow.vacancies.create.assert_not_called()
        uow.commit.assert_not_called()
        cache.invalidate.assert_not_called()

    def test_create_trigger_error_validation(self, uow, cache):
        # Arrange: триггер БД отклонил вилку зарплат
        uow.employers.find_by_user.return_value = m.employer_profile()
        uow.vacancies.create.side_effect = psycopg.errors.RaiseException(
            "from=200 > to=100")
        svc = VacancyService(uow, cache)

        # Act / Assert
        with pytest.raises(ValidationError) as exc:
            svc.create(m.employer_user(), city_id=1, title="Dev",
                       description=None, salary_from=200_000,
                       salary_to=100_000, employment_type="full",
                       experience_required=0, skill_ids=[])
        assert exc.value.status_code == 422
        uow.rollback.assert_called_once()
        uow.commit.assert_not_called()
        cache.invalidate.assert_not_called()

    def test_create_unique_violation_propagates(self, uow, cache):
        # Arrange: дубль skill_id в списке -> UniqueViolation из add_skill
        uow.employers.find_by_user.return_value = m.employer_profile()
        uow.vacancies.create.return_value = 9
        uow.vacancies.add_skill.side_effect = psycopg.errors.UniqueViolation(
            "vacancy_skills_pkey")
        svc = VacancyService(uow, cache)

        # Act / Assert: не поймано сервисом — пробрасывается
        with pytest.raises(psycopg.errors.UniqueViolation):
            svc.create(m.employer_user(), city_id=1, title="Dev",
                       description=None, salary_from=1, salary_to=2,
                       employment_type="full", experience_required=0,
                       skill_ids=[1, 1])
        uow.commit.assert_not_called()


class TestDeleteLondon:
    def test_delete_admin_unconditional(self, uow, cache):
        # Arrange
        uow.vacancies.delete.return_value = 1
        svc = VacancyService(uow, cache)

        # Act
        svc.delete(m.admin_user(), vacancy_id=5)

        # Assert
        uow.vacancies.delete.assert_called_once_with(5)
        uow.commit.assert_called_once()
        cache.invalidate.assert_called_once_with("stats:*")

    def test_delete_employer_own(self, uow, cache):
        # Arrange
        uow.employers.find_by_user.return_value = m.employer_profile(7)
        uow.vacancies.delete.return_value = 1
        svc = VacancyService(uow, cache)

        # Act
        svc.delete(m.employer_user("20"), vacancy_id=5)

        # Assert
        uow.vacancies.delete.assert_called_once_with(5, 7)

    def test_delete_employer_no_profile_not_found(self, uow, cache):
        # Arrange
        uow.employers.find_by_user.return_value = None
        uow.vacancies.delete.return_value = 0
        svc = VacancyService(uow, cache)

        # Act / Assert
        with pytest.raises(NotFoundError):
            svc.delete(m.employer_user("20"), vacancy_id=5)
        uow.vacancies.delete.assert_called_once_with(5, -1)
        uow.rollback.assert_called_once()
        cache.invalidate.assert_not_called()

    def test_delete_not_found_rowcount_zero(self, uow, cache):
        # Arrange
        uow.vacancies.delete.return_value = 0
        svc = VacancyService(uow, cache)

        # Act / Assert
        with pytest.raises(NotFoundError):
            svc.delete(m.admin_user(), vacancy_id=5)
        uow.rollback.assert_called_once()
        cache.invalidate.assert_not_called()
