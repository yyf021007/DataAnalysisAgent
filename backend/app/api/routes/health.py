from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    status: str
    message: str
    version: str


@router.get("/health", response_model=HealthResponse)
async def health_check():
    from app.config import settings
    return HealthResponse(
        status="ok",
        message="服务运行正常",
        version=settings.VERSION
    )
