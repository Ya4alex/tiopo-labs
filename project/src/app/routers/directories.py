from fastapi import APIRouter, Depends

from deps import get_directory_service
from services import DirectoryService

router = APIRouter(tags=["directories"])


@router.get("/cities")
def list_cities(q: str | None = None, limit: int = 100,
                svc: DirectoryService = Depends(get_directory_service)):
    return svc.list_cities(q, limit)


@router.get("/skills")
def list_skills(q: str | None = None, limit: int = 100,
                svc: DirectoryService = Depends(get_directory_service)):
    return svc.list_skills(q, limit)
