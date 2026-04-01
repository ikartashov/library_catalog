from fastapi import APIRouter, Response, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from ..schemas.health import HealthCheckResponse
from ...dependencies import DbSessionDep

router = APIRouter(prefix='/health', tags=['Health'])


@router.get(
    '/',
    response_model=HealthCheckResponse,
    summary="Health Check",
    description="Проверить состояние сервиса и подключение к БД",
)
async def health_check(db: DbSessionDep, response: Response) -> HealthCheckResponse:
    """
        Проверить здоровье сервиса.

        Проверяет:
        - Сервис запущен
        - Подключение к БД работает
        """
    # Простой запрос к БД
    try:
        await db.execute(text("SELECT 1"))
        db_status = "connected"
        overall_status = "healthy"
    except Exception:
        db_status = "disconnected"
        overall_status = "unhealthy"
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthCheckResponse(status=overall_status, database=db_status)
