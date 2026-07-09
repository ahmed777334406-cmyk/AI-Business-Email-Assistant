from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.emails import router as emails_router
from app.auth.routes import router as auth_router
from app.core.config import API_METADATA
from app.core.settings import Settings


settings = Settings()
app = FastAPI(**API_METADATA)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://*.vercel.app", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(auth_router)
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