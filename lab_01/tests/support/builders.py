from __future__ import annotations

import time


class UserBuilder:
    """dict пользователя в формате payload JWT, как у current_user."""

    def __init__(self):
        now = int(time.time())
        self._data = {
            "sub": "1", "role": "candidate", "iat": now, "exp": now + 3600,
        }

    def with_sub(self, sub):
        self._data["sub"] = str(sub)
        return self

    def with_role(self, role):
        self._data["role"] = role
        return self

    def build(self) -> dict:
        return dict(self._data)


class RegisterDataBuilder:
    """kwargs для AuthService.register."""

    def __init__(self):
        self._data = {
            "email": "user@example.com", "password": "secret-1",
            "full_name": "Иван Иванов", "role": "candidate",
            "birth_date": None, "gender": None,
            "company_name": None, "city_id": None,
        }

    def with_email(self, v):
        self._data["email"] = v
        return self

    def with_role(self, v):
        self._data["role"] = v
        return self

    def with_candidate_profile(self, birth_date, gender):
        self._data.update(birth_date=birth_date, gender=gender)
        return self

    def with_employer_profile(self, company_name, city_id):
        self._data.update(company_name=company_name, city_id=city_id)
        return self

    def build(self) -> dict:
        return dict(self._data)


class VacancyDataBuilder:
    """kwargs для VacancyService.create (без user)."""

    def __init__(self):
        self._data = {
            "city_id": 1, "title": "Backend-разработчик",
            "description": None, "salary_from": 100_000,
            "salary_to": 200_000, "employment_type": "full",
            "experience_required": 3, "skill_ids": [1],
        }

    def with_salary(self, salary_from, salary_to):
        self._data.update(salary_from=salary_from, salary_to=salary_to)
        return self

    def with_skills(self, skill_ids):
        self._data["skill_ids"] = list(skill_ids)
        return self

    def with_city(self, city_id):
        self._data["city_id"] = city_id
        return self

    def build(self) -> dict:
        return dict(self._data)


class ResumeDataBuilder:
    """kwargs для ResumeService.create (без user)."""

    def __init__(self):
        self._data = {
            "city_id": 1, "title": "Python-разработчик",
            "desired_salary": 150_000, "experience_years": 3,
            "skill_ids": [1],
        }

    def with_salary(self, desired_salary):
        self._data["desired_salary"] = desired_salary
        return self

    def with_experience(self, experience_years):
        self._data["experience_years"] = experience_years
        return self

    def with_skills(self, skill_ids):
        self._data["skill_ids"] = list(skill_ids)
        return self

    def build(self) -> dict:
        return dict(self._data)
