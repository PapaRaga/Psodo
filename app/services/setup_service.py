# app/services/setup_service.py
from app.services.services_imports import *
from app.services.user_service import create_user
from app.services.authentication_service import get_password_hash
from app.schemas.setup import (
    OrganisationSetupRequest,
    OrganisationSetupResponse,
    AdminCreateResponse,
    UserCredentials,
    AdminCreate
)
import logging

logger = logging.getLogger("setup_service")


def setup_organisation(
    db: Session,
    setup_data: OrganisationSetupRequest
) -> OrganisationSetupResponse:
    """
    Create a new organization with owner and admin user.
    
    Returns the organization and user credentials (including passwords).
    """
    # Check if organization already exists
    existing_org = db.query(Organisation).filter_by(
        organisation_name=setup_data.organisation_name
    ).first()
    if existing_org:
        raise HTTPException(
            status_code=409,
            detail=f"Organisation '{setup_data.organisation_name}' already exists"
        )

    # Create organization
    org = Organisation(
        organisation_name=setup_data.organisation_name,
        max_users=setup_data.max_users,
        grace_percent=setup_data.grace_percent
    )
    db.add(org)
    db.commit()
    db.refresh(org)
    logger.info(f"[SETUP] Created organisation: {org.organisation_id}")

    # Create owner user
    owner_user_data = UserCreate(
        fname=setup_data.owner.fname,
        lname=setup_data.owner.lname,
        username=setup_data.owner.username,
        email=setup_data.owner.email,
        password=setup_data.owner.password,
        user_group_id=None
    )
    owner = create_user(db, owner_user_data, org.organisation_id)
    owner.role = "org_owner"
    db.commit()
    db.refresh(owner)
    logger.info(f"[SETUP] Created org_owner: {owner.user_id}")

    # Create admin user
    admin_user_data = UserCreate(
        fname=setup_data.admin.fname,
        lname=setup_data.admin.lname,
        username=setup_data.admin.username,
        email=setup_data.admin.email,
        password=setup_data.admin.password,
        user_group_id=None
    )
    admin = create_user(db, admin_user_data, org.organisation_id)
    admin.role = "org_admin"
    db.commit()
    db.refresh(admin)
    logger.info(f"[SETUP] Created org_admin: {admin.user_id}")

    # Seed default report formats if owner is available
    if owner:
        from app.main.startup import seed_default_report_formats
        try:
            seed_default_report_formats(db, org, owner)
            logger.info("[SETUP] Default report formats seeded")
        except Exception as e:
            logger.warning(f"[SETUP] Could not seed default formats: {e}")

    # Return credentials
    return OrganisationSetupResponse(
        organisation_id=org.organisation_id,
        organisation_name=org.organisation_name,
        owner=UserCredentials(
            user_id=owner.user_id,
            username=owner.username,
            email=owner.email,
            fname=owner.fname,
            lname=owner.lname,
            role=owner.role,
            password=setup_data.owner.password
        ),
        admin=UserCredentials(
            user_id=admin.user_id,
            username=admin.username,
            email=admin.email,
            fname=admin.fname,
            lname=admin.lname,
            role=admin.role,
            password=setup_data.admin.password
        )
    )


def create_admin_for_organisation(
    db: Session,
    organisation_id: UUID,
    admin_data: AdminCreate,
    requesting_user: User
) -> AdminCreateResponse:
    """
    Create a new admin user for an existing organization.
    Only org_owner or org_admin can create new admins.
    """
    # Verify requesting user is authorized
    if requesting_user.role not in ("org_owner", "org_admin", "super_admin"):
        raise HTTPException(
            status_code=403,
            detail="Only org_owner or org_admin can create new admins"
        )

    # Verify organization exists
    org = db.query(Organisation).filter_by(
        organisation_id=organisation_id
    ).first()
    if not org:
        raise HTTPException(
            status_code=404,
            detail="Organisation not found"
        )

    # Verify requesting user belongs to the organization
    if requesting_user.organisation_id != organisation_id:
        raise HTTPException(
            status_code=403,
            detail="Cannot create admin for a different organisation"
        )

    # Create admin user
    admin_user_data = UserCreate(
        fname=admin_data.fname,
        lname=admin_data.lname,
        username=admin_data.username,
        email=admin_data.email,
        password=admin_data.password,
        user_group_id=None
    )
    admin = create_user(db, admin_user_data, organisation_id)
    admin.role = "org_admin"
    db.commit()
    db.refresh(admin)
    logger.info(f"[SETUP] Created org_admin: {admin.user_id} for org: {organisation_id}")

    return AdminCreateResponse(
        user_id=admin.user_id,
        username=admin.username,
        email=admin.email,
        fname=admin.fname,
        lname=admin.lname,
        role=admin.role,
        password=admin_data.password,
        organisation_id=admin.organisation_id
    )
