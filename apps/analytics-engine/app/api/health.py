"""Health check endpoint"""

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter()


@router.get("/health")
async def health_check():
    """Health check endpoint for the Analytics Engine"""
    checks = {
        "status": "ok",
        "database": "unknown",
        "openai": "unknown",
        "anthropic": "unknown",
    }

    # Check Turso connection
    if settings.turso_database_url:
        try:
            # Will implement actual check later
            checks["database"] = "configured"
        except Exception:
            checks["database"] = "error"
    else:
        checks["database"] = "not_configured"

    # Check OpenAI
    if settings.openai_api_key:
        checks["openai"] = "configured"
    else:
        checks["openai"] = "not_configured"

    # Check Anthropic
    if settings.anthropic_api_key:
        checks["anthropic"] = "configured"
    else:
        checks["anthropic"] = "not_configured"

    return checks
