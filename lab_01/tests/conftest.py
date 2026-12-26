import sys
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
APP_DIR = TESTS_DIR.parent.parent / "project" / "src" / "app"
for _p in (str(APP_DIR), str(TESTS_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from unittest.mock import Mock

import pytest

import security
from cache import CacheClient
from repositories import (
    CandidateRepository,
    DirectoryRepository,
    EmployerRepository,
    ResponseRepository,
    ResumeRepository,
    StatsRepository,
    UserRepository,
    VacancyRepository,
)
from support.fakes import FakeRedis


@pytest.fixture(autouse=True)
def _one_pbkdf2_iteration(monkeypatch):
    monkeypatch.setattr(security, "PBKDF2_ITERATIONS", 1)


@pytest.fixture
def uow():
    """Лондонский UnitOfWork: spec'd Mock для каждого репозитория.

    Сам uow остаётся обычным Mock — атрибуты репозиториев являются
    instance-атрибутами UnitOfWork и в spec-класс не входят.
    """
    uow = Mock()
    uow.users = Mock(spec=UserRepository)
    uow.candidates = Mock(spec=CandidateRepository)
    uow.employers = Mock(spec=EmployerRepository)
    uow.vacancies = Mock(spec=VacancyRepository)
    uow.resumes = Mock(spec=ResumeRepository)
    uow.responses = Mock(spec=ResponseRepository)
    uow.directories = Mock(spec=DirectoryRepository)
    uow.stats = Mock(spec=StatsRepository)
    return uow


@pytest.fixture
def cache():
    """Лондонский кэш: spec'd Mock, промах по умолчанию."""
    client = Mock(spec=CacheClient)
    client.get_json.return_value = None
    return client


@pytest.fixture
def fake_redis():
    """Классический двойник redis-клиента (внешняя граница)."""
    return FakeRedis()
