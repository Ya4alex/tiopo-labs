from fastapi import APIRouter, Depends, status

import schemas
import security
from deps import get_vacancy_service
from services import VacancyService

router = APIRouter(prefix="/vacancies", tags=["vacancies"])


@router.get("")
def list_vacancies(
    city_id: int | None = None,
    skill_id: int | None = None,
    title: str | None = None,
    salary_min: int | None = None,
    salary_max: int | None = None,
    limit: int = 50,
    offset: int = 0,
    svc: VacancyService = Depends(get_vacancy_service),
):
    return svc.list(
        city_id=city_id, skill_id=skill_id, title=title,
        salary_min=salary_min, salary_max=salary_max,
        limit=limit, offset=offset,
    )


@router.get("/{vacancy_id}")
def get_vacancy(vacancy_id: int, svc: VacancyService = Depends(get_vacancy_service)):
    return svc.get(vacancy_id)


@router.post("", status_code=201)
def create_vacancy(
    body: schemas.VacancyIn,
    user: dict = Depends(security.require_roles("employer", "admin")),
    svc: VacancyService = Depends(get_vacancy_service),
):
    return svc.create(
        user, body.city_id, body.title, body.description,
        body.salary_from, body.salary_to, body.employment_type,
        body.experience_required, body.skill_ids,
    )


@router.delete("/{vacancy_id}", status_code=204)
def delete_vacancy(
    vacancy_id: int,
    user: dict = Depends(security.require_roles("employer", "admin")),
    svc: VacancyService = Depends(get_vacancy_service),
):
    svc.delete(user, vacancy_id)
