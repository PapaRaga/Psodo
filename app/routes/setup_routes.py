# app/routes/setup_routes.py
from typing import Annotated
from app.routes.routes_imports import *
from app.schemas.setup import (
    OrganisationSetupRequest,
    OrganisationSetupResponse,
    AdminCreate,
    AdminCreateResponse
)
from app.services.setup_service import (
    setup_organisation,
    create_admin_for_organisation
)
from uuid import UUID
import logging

logger = logging.getLogger("setup_routes")

router = APIRouter(prefix="/setup", tags=["setup"])


@router.post("/organisation", response_model=OrganisationSetupResponse, status_code=201)
def setup_new_organisation(
    setup_data: OrganisationSetupRequest,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    """
    Create a new organization with owner and admin user.
    
    This endpoint is used for initial setup and returns all credentials needed.
    
    **Request body:**
    - organisation_name: Name of the new organization (must be unique)
    - max_users: Maximum number of users allowed (default: 10)
    - grace_percent: Grace percentage for user limits (default: 0)
    - owner: Owner user details (fname, lname, username, email, password)
    - admin: Admin user details (fname, lname, username, email, password)
    
    **Response:**
    - organisation_id: ID of the created organization
    - organisation_name: Name of the created organization
    - owner: Owner user credentials (including password)
    - admin: Admin user credentials (including password)
    
    **Security Note:** Passwords are returned only in the response. Make sure to store them securely.
    """

    get_current_user_from_token(response, token, db)


    logger.info(f"[SETUP ROUTE] Creating new organisation: {setup_data.organisation_name}")
    return setup_organisation(db, setup_data)


@router.post(
    "/organisation/{organisation_id}/admins",
    response_model=AdminCreateResponse,
    status_code=201
)
def create_admin_user(
    organisation_id: UUID,
    admin_data: AdminCreate,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    """
    Create a new admin user for an existing organization.
    
    Only org_owner or org_admin can create new admins.
    
    **Path parameters:**
    - organisation_id: UUID of the organization
    
    **Request body:**
    - fname: First name
    - lname: Last name
    - username: Unique username
    - email: Unique email address
    - password: Password for the admin user
    
    **Response:**
    - user_id: ID of the created admin
    - username: Username
    - email: Email address
    - fname: First name
    - lname: Last name
    - role: "org_admin"
    - password: Password (only returned on creation)
    - organisation_id: ID of the organization
    
    **Security Note:** Password is returned only in the response. Make sure to store it securely.
    """
    requesting_user = get_current_user_from_token(response, token, db)
    logger.info(
        f"[SETUP ROUTE] User {requesting_user.user_id} creating admin for org {organisation_id}"
    )
    return create_admin_for_organisation(db, organisation_id, admin_data, requesting_user)
