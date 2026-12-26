from fastapi import APIRouter, Depends, status

import schemas
import security
from deps import get_resume_service
from services import ResumeService

router = APIRouter(prefix="/resumes", tags=["resumes"])


@router.get("")
def list_resumes(
    city_id: int | None = None,
    skill_id: int | None = None,
    salary_min: int | None = None,
    salary_max: int | None = None,
    limit: int = 50,
    offset: int = 0,
    user: dict = Depends(security.require_roles("employer", "analyst", "admin")),
    svc: ResumeService = Depends(get_resume_service),
):
    return svc.list(
        city_id=city_id, skill_id=skill_id,
        salary_min=salary_min, salary_max=salary_max,
        limit=limit, offset=offset,
    )


@router.post("", status_code=201)
def create_resume(
    body: schemas.ResumeIn,
    user: dict = Depends(security.require_roles("candidate")),
    svc: ResumeService = Depends(get_resume_service),
):
    return svc.create(
        user, body.city_id, body.title, body.desired_salary,
        body.experience_years, body.skill_ids,
    )


@router.delete("/{resume_id}", status_code=204)
def delete_resume(
    resume_id: int,
    user: dict = Depends(security.require_roles("candidate", "admin")),
    svc: ResumeService = Depends(get_resume_service),
):
    svc.delete(user, resume_id)
