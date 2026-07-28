from datetime import datetime
from fastapi import APIRouter
from app.schemas.responses import HealthResponse
from app.core.config import settings

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
def health_check():
    return HealthResponse(
        status="healthy",
        version=settings.PROJECT_VERSION,
        timestamp=datetime.utcnow()
    )
