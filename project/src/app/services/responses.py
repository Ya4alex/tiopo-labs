import psycopg

from errors import ConflictError, ForbiddenError, NotFoundError


class ResponseService:
    def __init__(self, uow):
        self._uow = uow

    def list(self, user: dict, vacancy_id=None):
        if user["role"] == "candidate":
            return self._uow.responses.list_for_candidate(user["sub"], vacancy_id)
        return self._uow.responses.list_all(vacancy_id)

    def create(self, user: dict, vacancy_id: int, resume_id: int):
        candidate = self._uow.candidates.find_by_user(user["sub"])
        if candidate is None:
            raise ForbiddenError("Профиль кандидата не найден")
        if not self._uow.resumes.is_owned_by(resume_id, candidate["id"]):
            raise ForbiddenError("Можно откликаться только своим резюме")
        try:
            response_id = self._uow.responses.create(vacancy_id, resume_id)
        except psycopg.errors.UniqueViolation:
            self._uow.rollback()
            raise ConflictError("Отклик на эту вакансию уже отправлен")
        self._uow.commit()
        return {"id": response_id}

    def update_status(self, response_id: int, status: str):
        rowcount = self._uow.responses.update_status(response_id, status)
        if rowcount == 0:
            self._uow.rollback()
            raise NotFoundError("Отклик не найден")
        self._uow.commit()
        return {"id": response_id, "status": status}
