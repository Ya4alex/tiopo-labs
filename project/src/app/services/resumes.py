from errors import ForbiddenError, NotFoundError


class ResumeService:
    def __init__(self, uow):
        self._uow = uow

    def list(self, city_id=None, skill_id=None, salary_min=None,
             salary_max=None, limit=50, offset=0):
        return self._uow.resumes.list(
            city_id=city_id, skill_id=skill_id,
            salary_min=salary_min, salary_max=salary_max,
            limit=limit, offset=offset,
        )

    def create(self, user: dict, city_id, title, desired_salary,
               experience_years, skill_ids):
        candidate = self._uow.candidates.find_by_user(user["sub"])
        if candidate is None:
            raise ForbiddenError("Профиль кандидата не найден")
        resume_id = self._uow.resumes.create(
            candidate["id"], city_id, title, desired_salary, experience_years,
        )
        for skill_id in skill_ids:
            self._uow.resumes.add_skill(resume_id, skill_id)
        self._uow.commit()
        return {"id": resume_id}

    def delete(self, user: dict, resume_id: int):
        if user["role"] == "admin":
            rowcount = self._uow.resumes.delete(resume_id)
        else:
            candidate = self._uow.candidates.find_by_user(user["sub"])
            rowcount = self._uow.resumes.delete(
                resume_id, candidate["id"] if candidate else -1,
            )
        if rowcount == 0:
            self._uow.rollback()
            raise NotFoundError("Резюме не найдено")
        self._uow.commit()
