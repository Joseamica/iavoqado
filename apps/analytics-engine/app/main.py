"""IAvoqado Analytics Engine - Main FastAPI Application"""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health, discovery, onboarding, query, ingestion
from app.core.config import settings
from app.services.database import DatabaseService


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events"""
    # Reset database client on startup to ensure fresh connection
    DatabaseService.reset_client()
    print("Database client reset - fresh connection established")
    yield
    # Cleanup on shutdown
    DatabaseService.reset_client()


app = FastAPI(
    title="IAvoqado Analytics Engine",
    description="AI Business Agent - Analytics Processing Engine",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, tags=["Health"])
app.include_router(discovery.router, prefix="/api/discovery", tags=["Discovery"])
app.include_router(onboarding.router, prefix="/api/onboarding", tags=["Onboarding"])
app.include_router(query.router, prefix="/api/query", tags=["Query"])
app.include_router(ingestion.router, prefix="/api/ingestion", tags=["Ingestion"])


@app.get("/")
async def root():
    return {
        "name": "IAvoqado Analytics Engine",
        "version": "0.1.0",
        "status": "running",
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.port,
        reload=settings.debug,
    )
