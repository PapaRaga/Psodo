# app/routes/health.py

from app.routes.routes_imports import *

router = APIRouter(tags=["health"])


@router.get("/health", status_code=OK)
def health_check():
    """Health check endpoint to verify service is running."""
    return {"status": "ok"}