"""E2E-тест демонстрационного сценария (задание 3): сквозной путь MVP
через живой HTTP API стенда. Один файл — один тест из нескольких шагов
(требование 17а), arrange один раз в начале (17б).

Сценарий: кандидат регистрируется → создаёт резюме → откликается на
seed-вакансию → seed-работодатель логинится, видит отклик и переводит
его в «viewed» → аналитик смотри статистику.
"""

import os
import uuid

import requests

BASE = os.environ.get("E2E_API_URL", "http://app:8000")
EMPLOYER = {"email": "e2e-employer@lab2.io", "password": "employer12345"}
SEED_VACANCY_ID = 900001
CITY_ID = 900001
SKILL_ID = 900001


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


def test_vacancy_response_demo_flow():
    # Arrange (один раз): уникальный email кандидата на каждый прогон —
    # тест воспроизводим сколько угодно раз подряд (требование 14).
    cand_email = f"cand-{uuid.uuid4().hex[:8]}@e2e.io"

    # Шаг 1. Стенд жив.
    r = requests.get(f"{BASE}/health", timeout=10)
    assert r.status_code == 200 and r.json()["status"] == "ok"

    # Шаг 2. Кандидат регистрируется — получает токен.
    r = requests.post(f"{BASE}/auth/register", timeout=10, json={
        "email": cand_email, "password": "candidate123",
        "full_name": "E2E Кандидат", "role": "candidate",
        "birth_date": "1998-04-12", "gender": "male",
    })
    assert r.status_code == 201, r.text
    cand_token = r.json()["access_token"]

    # Шаг 3. Кандидат создаёт резюме.
    r = requests.post(f"{BASE}/resumes", timeout=10,
                      headers=_auth(cand_token), json={
                          "city_id": CITY_ID, "title": "E2E Резюме",
                          "desired_salary": 180000, "experience_years": 3,
                          "skill_ids": [SKILL_ID],
                      })
    assert r.status_code == 201, r.text
    resume_id = r.json()["id"]

    # Шаг 4. Кандидат откликается на seed-вакансию.
    r = requests.post(f"{BASE}/responses", timeout=10,
                      headers=_auth(cand_token), json={
                          "vacancy_id": SEED_VACANCY_ID,
                          "resume_id": resume_id,
                      })
    assert r.status_code == 201, r.text
    response_id = r.json()["id"]

    # Шаг 5. Работодатель логинится.
    r = requests.post(f"{BASE}/auth/login", timeout=10, json=EMPLOYER)
    assert r.status_code == 200, r.text
    emp_token = r.json()["access_token"]

    # Шаг 6. Работодатель видит отклик на свою вакансию.
    r = requests.get(f"{BASE}/responses",
                     params={"vacancy_id": SEED_VACANCY_ID}, timeout=10,
                     headers=_auth(emp_token))
    assert r.status_code == 200
    ids = [resp["id"] for resp in r.json()]
    assert response_id in ids

    # Шаг 7. Работодатель переводит отклик в «просмотрено».
    r = requests.patch(f"{BASE}/responses/{response_id}", timeout=10,
                       headers=_auth(emp_token), json={"status": "viewed"})
    assert r.status_code == 200 and r.json()["status"] == "viewed"

    # Шаг 8. Аналитик смотри статистику зарплат.
    an_email = f"analyst-{uuid.uuid4().hex[:8]}@e2e.io"
    r = requests.post(f"{BASE}/auth/register", timeout=10, json={
        "email": an_email, "password": "analyst123",
        "full_name": "E2E Аналитик", "role": "analyst",
    })
    assert r.status_code == 201, r.text
    an_token = r.json()["access_token"]

    r = requests.get(f"{BASE}/stats/salary", timeout=10,
                     headers=_auth(an_token))
    assert r.status_code == 200
    stats = r.json()
    assert stats["vacancies_count"] >= 1
    assert stats["min_salary"] >= 1
