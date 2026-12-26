from fastapi import Depends, FastAPI, Request
from fastapi.responses import JSONResponse

from deps import get_cache
from errors import DomainError
from routers import auth, directories, resumes, responses, stats, vacancies

app = FastAPI(
    title="Salary Analysis API",
    description="API доступа к базе данных анализа зарплат на российском рынке труда",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(directories.router)
app.include_router(vacancies.router)
app.include_router(resumes.router)
app.include_router(responses.router)
app.include_router(stats.router)


@app.exception_handler(DomainError)
def domain_error_handler(request: Request, exc: DomainError):
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})


@app.get("/health", tags=["service"])
def health(cache_client=Depends(get_cache)):
    return {"status": "ok", "cache": cache_client.ping()}
