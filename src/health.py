from fastapi import APIRouter

from src.models import HealthCheckResponse

health_router = APIRouter(prefix='/health')


@health_router.get(path='', response_model=HealthCheckResponse)
async def get_health():
    return HealthCheckResponse(message="OK").model_dump(exclude_unset=True)