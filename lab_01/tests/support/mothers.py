from __future__ import annotations

from decimal import Decimal

from support.builders import (
    RegisterDataBuilder,
    ResumeDataBuilder,
    UserBuilder,
    VacancyDataBuilder,
)


# --- user dicts (payload JWT) ---

def candidate_user(sub="10") -> dict:
    return UserBuilder().with_sub(sub).with_role("candidate").build()


def employer_user(sub="20") -> dict:
    return UserBuilder().with_sub(sub).with_role("employer").build()


def analyst_user(sub="30") -> dict:
    return UserBuilder().with_sub(sub).with_role("analyst").build()


def admin_user(sub="99") -> dict:
    return UserBuilder().with_sub(sub).with_role("admin").build()


# --- kwargs для сервисов ---

def register_candidate(**over) -> dict:
    data = RegisterDataBuilder().build()
    data.update(over)
    return data


def register_employer(**over) -> dict:
    data = RegisterDataBuilder().with_role("employer").build()
    data.update(over)
    return data


def vacancy_kwargs(**over) -> dict:
    data = VacancyDataBuilder().build()
    data.update(over)
    return data


def resume_kwargs(**over) -> dict:
    data = ResumeDataBuilder().build()
    data.update(over)
    return data


# --- строки репозиториев (формат dict_row) ---

def user_row(**over) -> dict:
    row = {"id": 10, "email": "user@example.com",
           "password_hash": "aa$bb", "full_name": "Иван Иванов",
           "role": "candidate", "registered_at": 1}
    row.update(over)
    return row


def candidate_profile(cand_id=5, **over) -> dict:
    row = {"id": cand_id, "user_id": 10,
           "birth_date": "1990-01-01", "gender": "male"}
    row.update(over)
    return row


def employer_profile(emp_id=7, **over) -> dict:
    row = {"id": emp_id, "user_id": 20, "name": "ООО Ромашка",
           "city_id": 1}
    row.update(over)
    return row


def vacancy_row(**over) -> dict:
    row = {"id": 1, "employer_id": 7, "city_id": 1,
           "title": "Backend-разработчик", "description": None,
           "salary_from": 100_000, "salary_to": 200_000,
           "employment_type": "full", "experience_required": 3,
           "published_at": 1, "skill_ids": [1]}
    row.update(over)
    return row


def resume_row(**over) -> dict:
    row = {"id": 1, "candidate_id": 5, "city_id": 1,
           "title": "Python-разработчик", "desired_salary": 150_000,
           "experience_years": 3, "published_at": 1}
    row.update(over)
    return row


def response_row(**over) -> dict:
    row = {"id": 1, "vacancy_id": 1, "resume_id": 1,
           "status": "sent", "responded_at": 1}
    row.update(over)
    return row


def stats_row(**over) -> dict:
    row = {"vacancies_count": 3, "avg_salary": Decimal("150000.00"),
           "min_salary": 100_000, "max_salary": 200_000,
           "median_salary": Decimal("150000.00")}
    row.update(over)
    return row


def city_row(**over) -> dict:
    row = {"id": 1, "name": "Москва", "region": "Москва",
           "population": 13_000_000}
    row.update(over)
    return row


def skill_row(**over) -> dict:
    row = {"id": 1, "name": "Python"}
    row.update(over)
    return row
