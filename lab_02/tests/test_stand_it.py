import sys
import uuid
from pathlib import Path

import psycopg
import pytest
import redis
from psycopg.rows import dict_row

sys.path.insert(
    0, str(Path(__file__).resolve().parents[2] / "project" / "src" / "app")
)

import config  # noqa: E402
import security  # noqa: E402
from cache import CacheClient  # noqa: E402
from deps import UnitOfWork  # noqa: E402
from errors import ConflictError  # noqa: E402
from services import AuthService, StatsService, VacancyService  # noqa: E402


def connect(autocommit=True):
    return psycopg.connect(
        host=config.DB_HOST, port=config.DB_PORT, dbname=config.DB_NAME,
        user=config.DB_USER, password=config.DB_PASSWORD,
        row_factory=dict_row, autocommit=autocommit,
    )


@pytest.fixture(autouse=True)
def clean_storage(monkeypatch):
    """Пустые бизнес-таблицы + пустой Redis перед каждым тестом;
    хэш — реальный код на 1 итерации (как в ЛР1)."""
    monkeypatch.setattr(security, "PBKDF2_ITERATIONS", 1)
    with connect() as c:
        # DELETE, а не TRUNCATE: построчные блокировки не конфликтуют
        # с читающими соединениями app (иначе — дедлоки).
        c.execute(
            "DELETE FROM responses; DELETE FROM resume_skills;"
            " DELETE FROM vacancy_skills; DELETE FROM resumes;"
            " DELETE FROM vacancies; DELETE FROM candidates;"
            " DELETE FROM employers; DELETE FROM users"
        )
    r = redis.Redis(host=config.REDIS_HOST, port=config.REDIS_PORT)
    r.flushdb()
    r.close()
    yield


@pytest.fixture
def uow():
    """Рабочее соединение компонента + настоящий UnitOfWork."""
    c = connect(autocommit=False)
    yield UnitOfWork(c)
    c.close()


# --- маленькие помощники: реальные строки через реальные репозитории ---

def employer(uow):
    uid = uow.users.create(
        f"emp-{uuid.uuid4().hex[:6]}@t.io", "h", "Работодатель", "employer")
    uow.employers.create(uid, "ООО Тест", 900001)
    return {"id": uid, "user": {"sub": str(uid), "role": "employer"},
            "profile": uow.employers.find_by_user(uid)}


def vacancy(uow, employer_row, **kw):
    return uow.vacancies.create(
        employer_row["profile"]["id"], 900001,
        kw.get("title", "Backend-разработчик"), "",
        kw.get("salary_from", 100000), kw.get("salary_to", 200000),
        "full", 1)


# --- репозитории: ограничения и логика схемы ---

def test_user_unique_email(uow):
    uow.users.create("a@t.io", "h", "Анна", "candidate")
    assert uow.users.find_by_email("a@t.io")["role"] == "candidate"

    with pytest.raises(psycopg.errors.UniqueViolation):
        uow.users.create("a@t.io", "h", "Боря", "employer")


def test_vacancy_trigger_rejects_inverted_salary(uow):
    # salary_from > salary_to — триггер БД, а не код приложения
    with pytest.raises(psycopg.errors.RaiseException):
        vacancy(uow, employer(uow), salary_from=300000, salary_to=100000)


def test_vacancy_search_by_title_and_salary(uow):
    emp = employer(uow)
    vacancy(uow, emp, title="Backend-разработчик")
    vacancy(uow, emp, title="Frontend", salary_from=50000,
            salary_to=70000)

    assert len(uow.vacancies.list(title="разраб")) == 1
    assert len(uow.vacancies.list(salary_min=90000)) == 1


def test_response_foreign_key(uow):
    with pytest.raises(psycopg.errors.ForeignKeyViolation):
        uow.responses.create(999999, 999999)


# --- агрегация plpgsql-функцией get_salary_stats ---

def test_stats_aggregation(uow):
    emp = employer(uow)
    vacancy(uow, emp)
    vacancy(uow, emp, salary_from=300000, salary_to=400000)

    row = uow.stats.salary_stats()
    assert row["vacancies_count"] == 2
    assert row["min_salary"] == 100000 and row["max_salary"] == 400000


# --- сервисы: транзакции и реальный кэш ---

def test_register_conflict_rolls_back(uow):
    svc = AuthService(uow)
    svc.register("dup@t.io", "pw", "Первый", "candidate")

    with pytest.raises(ConflictError):
        svc.register("dup@t.io", "pw", "Второй", "employer")

    # rollback реальный: второй строки нет при чтении ДРУГИМ соединением
    with connect() as check:
        n = check.execute("SELECT count(*) n FROM users").fetchone()["n"]
    assert n == 1


def test_vacancy_create_commits_and_invalidates_cache(uow):
    r = redis.Redis(host=config.REDIS_HOST, port=config.REDIS_PORT,
                    decode_responses=True)
    cache = CacheClient(r)
    stats = StatsService(uow, cache)
    vac = VacancyService(uow, cache)

    assert stats.salary_stats()["vacancies_count"] == 0  # кэш «прогрет»
    emp = employer(uow)
    out = vac.create(emp["user"], 900001, "Dev", "", 100000, 200000,
                     "full", 1, [])

    # commit виден из другого соединения
    with connect() as check:
        assert check.execute("SELECT title FROM vacancies WHERE id = %s",
                             (out["id"],)).fetchone()["title"] == "Dev"
    # кэш инвалидирован: статистика уже видит новую вакансию
    assert stats.salary_stats()["vacancies_count"] == 1
    r.close()
