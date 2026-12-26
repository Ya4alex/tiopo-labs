from fastapi import APIRouter, Depends

import schemas
import security
from deps import get_stats_service
from services import StatsService

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/salary", response_model=schemas.SalaryStatsOut)
def salary_stats(
    city_id: int | None = None,
    skill_id: int | None = None,
    user: dict = Depends(security.require_roles("analyst", "admin")),
    svc: StatsService = Depends(get_stats_service),
):
    return svc.salary_stats(city_id, skill_id)
