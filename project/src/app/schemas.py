from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str
    role: Literal["candidate", "employer", "analyst"]
    birth_date: date | None = None
    gender: Literal["male", "female"] | None = None
    company_name: str | None = None
    city_id: int | None = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class VacancyIn(BaseModel):
    city_id: int
    title: str
    description: str | None = None
    salary_from: int = Field(gt=0)
    salary_to: int = Field(gt=0)
    employment_type: Literal["full", "part", "remote", "shift", "internship"]
    experience_required: int = Field(ge=0, le=30)
    skill_ids: list[int] = []


class VacancyOut(VacancyIn):
    id: int
    employer_id: int
    published_at: datetime


class ResumeIn(BaseModel):
    city_id: int
    title: str
    desired_salary: int = Field(gt=0)
    experience_years: int = Field(ge=0, le=60)
    skill_ids: list[int] = []


class ResumeOut(ResumeIn):
    id: int
    candidate_id: int
    published_at: datetime


class ResponseIn(BaseModel):
    vacancy_id: int
    resume_id: int


class ResponseStatusIn(BaseModel):
    status: Literal["viewed", "invited", "rejected"]


class SalaryStatsOut(BaseModel):
    vacancies_count: int
    avg_salary: float | None
    min_salary: int | None
    max_salary: int | None
    median_salary: float | None
    cached: bool
