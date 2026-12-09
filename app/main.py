
from contextlib import asynccontextmanager
from app.api.routes.auth import router as auth_router
from fastapi import FastAPI

from app.api.routes.incidents import router as incidents_router
from app.api.routes.approvals import router as approvals_router
from app.api.routes.investigations import router as investigations_router

from app.config.settings import settings
from app.database.session import close_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await close_db()


app = FastAPI(
    title=settings.app_name,
    description="AI-powered IT Operations Incident Investigation Agent",
    version="1.0.0",
    lifespan=lifespan,
)


# API routes

app.include_router(
    auth_router,
    prefix="/api/v1"
)

app.include_router(
    incidents_router,
    prefix="/api/v1",
)

app.include_router(
    approvals_router,
    prefix="/api/v1",
)

app.include_router(
    investigations_router,
    prefix="/api/v1",
)



# Health check
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": settings.app_name,
    }
