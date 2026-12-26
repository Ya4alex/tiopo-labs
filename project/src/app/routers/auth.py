from fastapi import APIRouter, Depends, status

import schemas
from deps import get_auth_service
from services import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=schemas.TokenOut, status_code=201)
def register(body: schemas.RegisterIn,
             svc: AuthService = Depends(get_auth_service)):
    return svc.register(
        body.email, body.password, body.full_name, body.role,
        birth_date=body.birth_date, gender=body.gender,
        company_name=body.company_name, city_id=body.city_id,
    )


@router.post("/login", response_model=schemas.TokenOut)
def login(body: schemas.LoginIn, svc: AuthService = Depends(get_auth_service)):
    return svc.login(body.email, body.password)
