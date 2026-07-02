from fastapi import FastAPI

from app.api.emails import router as emails_router
from app.auth.routes import router as auth_router
from app.core.config import API_METADATA
from app.core.settings import Settings
from app.gmail.routes import router as gmail_router


settings = Settings()
app = FastAPI(**API_METADATA)
app.include_router(auth_router)
app.include_router(gmail_router)
app.include_router(emails_router)


@app.get("/", tags=["Health"])
async def read_root():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "status": "running",
    }


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "healthy"}