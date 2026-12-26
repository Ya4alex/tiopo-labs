import psycopg

from errors import ForbiddenError, NotFoundError, ValidationError


class VacancyService:
    def __init__(self, uow, cache):
        self._uow = uow
        self._cache = cache

    def list(self, city_id=None, skill_id=None, title=None,
             salary_min=None, salary_max=None, limit=50, offset=0):
        return self._uow.vacancies.list(
            city_id=city_id, skill_id=skill_id, title=title,
            salary_min=salary_min, salary_max=salary_max,
            limit=limit, offset=offset,
        )

    def get(self, vacancy_id: int):
        row = self._uow.vacancies.get(vacancy_id)
        if row is None:
            raise NotFoundError("Вакансия не найдена")
        return row

    def create(self, user: dict, city_id, title, description, salary_from,
               salary_to, employment_type, experience_required, skill_ids):
        employer = self._uow.employers.find_by_user(user["sub"])
        if employer is None:
            raise ForbiddenError("Профиль работодателя не найден")
        try:
            vacancy_id = self._uow.vacancies.create(
                employer["id"], city_id, title, description,
                salary_from, salary_to, employment_type, experience_required,
            )
            for skill_id in skill_ids:
                self._uow.vacancies.add_skill(vacancy_id, skill_id)
        except psycopg.errors.RaiseException as exc:
            self._uow.rollback()
            raise ValidationError(str(exc))
        self._uow.commit()
        self._cache.invalidate("stats:*")
        return {"id": vacancy_id}

    def delete(self, user: dict, vacancy_id: int):
        if user["role"] == "admin":
            rowcount = self._uow.vacancies.delete(vacancy_id)
        else:
            employer = self._uow.employers.find_by_user(user["sub"])
            rowcount = self._uow.vacancies.delete(
                vacancy_id, employer["id"] if employer else -1,
            )
        if rowcount == 0:
            self._uow.rollback()
            raise NotFoundError("Вакансия не найдена")
        self._uow.commit()
        self._cache.invalidate("stats:*")
