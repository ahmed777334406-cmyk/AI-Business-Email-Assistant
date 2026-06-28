from fastapi import FastAPI

from app.core.config import API_METADATA
from app.core.settings import Settings


settings = Settings()
app = FastAPI(**API_METADATA)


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
