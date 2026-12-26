from fastapi import APIRouter, Depends, status

import schemas
import security
from deps import get_response_service
from services import ResponseService

router = APIRouter(prefix="/responses", tags=["responses"])


@router.get("")
def list_responses(
    vacancy_id: int | None = None,
    user: dict = Depends(security.require_roles("candidate", "employer", "admin")),
    svc: ResponseService = Depends(get_response_service),
):
    return svc.list(user, vacancy_id)


@router.post("", status_code=201)
def create_response(
    body: schemas.ResponseIn,
    user: dict = Depends(security.require_roles("candidate")),
    svc: ResponseService = Depends(get_response_service),
):
    return svc.create(user, body.vacancy_id, body.resume_id)


@router.patch("/{response_id}")
def update_response_status(
    response_id: int,
    body: schemas.ResponseStatusIn,
    user: dict = Depends(security.require_roles("employer", "admin")),
    svc: ResponseService = Depends(get_response_service),
):
    return svc.update_status(response_id, body.status)
