from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import engine, Base
from app.api import models as models_router
from app.api import deployments as deployments_router
from app.api import health as health_router


Base.metadata.create_all(bind=engine)


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="MLOps Platform",
    description="Machine Learning Operations Platform",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_router.router, tags=["health"])
app.include_router(models_router.router, prefix="/api/v1", tags=["models"])
app.include_router(deployments_router.router, prefix="/api/v1", tags=["deployments"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
