# app/services/admin_auth_service.py
# Admin authentication is now handled by the unified authentication_service.
# This file re-exports validate_password for backward import compatibility.
from app.services.authentication_service import validate_password  # noqa: F401
