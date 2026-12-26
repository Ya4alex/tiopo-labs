from fastapi import Depends

import cache
import db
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
from services import (
    AuthService,
    DirectoryService,
    ResponseService,
    ResumeService,
    StatsService,
    VacancyService,
)


class UnitOfWork:
    def __init__(self, conn):
        self.conn = conn
        self.users = UserRepository(conn)
        self.candidates = CandidateRepository(conn)
        self.employers = EmployerRepository(conn)
        self.vacancies = VacancyRepository(conn)
        self.resumes = ResumeRepository(conn)
        self.responses = ResponseRepository(conn)
        self.directories = DirectoryRepository(conn)
        self.stats = StatsRepository(conn)

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()


def get_uow():
    conn = db.create_conn()
    try:
        yield UnitOfWork(conn)
    finally:
        conn.close()


_cache_client = None


def get_cache():
    global _cache_client
    if _cache_client is None:
        _cache_client = cache.make_cache()
    return _cache_client


def get_auth_service(uow: UnitOfWork = Depends(get_uow)):
    return AuthService(uow)


def get_vacancy_service(uow: UnitOfWork = Depends(get_uow),
                        cache_client=Depends(get_cache)):
    return VacancyService(uow, cache_client)


def get_resume_service(uow: UnitOfWork = Depends(get_uow)):
    return ResumeService(uow)


def get_response_service(uow: UnitOfWork = Depends(get_uow)):
    return ResponseService(uow)


def get_stats_service(uow: UnitOfWork = Depends(get_uow),
                      cache_client=Depends(get_cache)):
    return StatsService(uow, cache_client)


def get_directory_service(uow: UnitOfWork = Depends(get_uow)):
    return DirectoryService(uow)
