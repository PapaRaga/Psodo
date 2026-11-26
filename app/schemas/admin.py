# app/schemas/admin.py
# Admin is now a User with role "org_admin" or "org_owner".
# AdminResponse is kept as an alias for backward import compatibility.
from app.schemas.user import UserResponse as AdminResponse  # noqa: F401
