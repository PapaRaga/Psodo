# app/services/admin_service.py
from app.services.services_imports import *
from app.services.authentication_service import validate_token, get_token, validate_password
from app.services.user_service import get_user_by_id, create_user
import math

def get_current_user_from_token(
    response: Response,
    token: str,
    db: Session,
) -> User:
    payload = validate_token(response, token)

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=UNAUTHORIZED, detail="Invalid token payload")

    user = get_user_by_id(db, UUID(user_id), "SYSTEM", "SYSTEM", "SYSTEM")
    if not user:
        raise HTTPException(status_code=UNAUTHORIZED, detail="User not found")

    return user


def require_user(response: Response, db: Session = Depends(get_db), token: str = Depends(get_token)):
    return get_current_user_from_token(response, token, db)


def require_role(user, *roles):
    if user.role not in roles:
        raise HTTPException(status_code=FORBIDDEN, detail="Insufficient role")


# ---------------------------------------------------------------------------
# Elevation
# ---------------------------------------------------------------------------

def request_elevation(user: User, body: ElevationRequestBody, db: Session):
    require_role(user, "org_admin", "org_owner")

    req = ElevationRequest(
        requestor_id=user.user_id,
        requested_scopes=body.scopes,
        requested_duration_minutes=body.duration_minutes,
    )
    db.add(req)
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="ELEVATION_REQUEST",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"request_id": str(req.request_id), "scopes": body.scopes, "duration": body.duration_minutes},
    )

    return {"message": "Elevation requested", "request_id": str(req.request_id)}


def reject_elevation(user: User, request_id: str, db: Session):
    require_role(user, "org_owner")

    req = db.query(ElevationRequest).filter_by(request_id=request_id, status="pending").first()
    if not req:
        raise HTTPException(NOT_FOUND, "Request not found")

    requestor = db.query(User).filter_by(user_id=req.requestor_id).first()
    if not requestor or requestor.organisation_id != user.organisation_id:
        raise HTTPException(FORBIDDEN, "Request not in organisation")

    req.status = "rejected"
    req.approved_by_id = user.user_id
    req.approved_at = datetime.now(timezone.utc)
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="ELEVATION_REJECTED",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"request_id": str(request_id)},
    )

    return {"message": "Rejected"}


def approve_elevation(user: User, request_id: str, db: Session):
    require_role(user, "org_owner")

    req = db.query(ElevationRequest).filter_by(request_id=request_id, status="pending").first()
    if not req:
        raise HTTPException(NOT_FOUND, "Request not found")

    requestor = db.query(User).filter_by(user_id=req.requestor_id).first()
    if not requestor or requestor.organisation_id != user.organisation_id:
        raise HTTPException(FORBIDDEN, "Request not in organisation")

    expires = datetime.now(timezone.utc) + timedelta(minutes=req.requested_duration_minutes)

    elevation = AdminElevation(
        user_id=req.requestor_id,
        approved_by_id=user.user_id,
        scopes=req.requested_scopes,
        expires_at=expires,
    )
    db.add(elevation)

    req.status = "approved"
    req.approved_by_id = user.user_id
    req.approved_at = datetime.now(timezone.utc)
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="ELEVATION_APPROVED",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"request_id": str(request_id), "scopes": req.requested_scopes, "expires": str(expires)},
    )

    return {"message": "Elevated"}


def revoke_elevation(user: User, elevation_id: str, db: Session):
    require_role(user, "org_owner")

    elevation = db.query(AdminElevation).filter_by(elevation_id=elevation_id, active=True).first()

    if elevation:
        elevated_user = db.query(User).filter_by(user_id=elevation.user_id).first()
        if elevated_user and elevated_user.organisation_id != user.organisation_id:
            raise HTTPException(FORBIDDEN, "Elevation not in organisation")

        elevation.active = False
        db.commit()

        log_audit(
            db,
            log_type="admin",
            action="ELEVATION_REVOKED",
            organisation_id=user.organisation_id,
            actor_user_id=user.user_id,
            actor_name=f"{user.fname} {user.lname}",
            extra={"elevation_id": str(elevation_id)},
        )

    return {"message": "Revoked"}


def check_elevation(user: User, required_scopes: List[str], db: Session):
    now = datetime.now(timezone.utc)

    db.query(AdminElevation).filter(
        AdminElevation.user_id == user.user_id,
        AdminElevation.active == True,
        AdminElevation.expires_at <= now,
    ).update({"active": False}, synchronize_session=False)
    db.commit()

    elevations = (
        db.query(AdminElevation)
        .filter(
            AdminElevation.user_id == user.user_id,
            AdminElevation.active == True,
            AdminElevation.expires_at > now,
        )
        .all()
    )

    has_scope = any(all(scope in e.scopes for scope in required_scopes) for e in elevations)

    if not has_scope:
        raise HTTPException(FORBIDDEN, "Insufficient elevation")


# ---------------------------------------------------------------------------
# User management (requires org_admin or org_owner + elevation)
# ---------------------------------------------------------------------------

def search_users_for_admin(user: User, query: str, db: Session):
    words = query.strip().lower().split()
    q = db.query(User).filter(User.organisation_id == user.organisation_id)
    for word in words:
        pattern = f"%{word}%"
        q = q.filter(or_(func.lower(User.username).like(pattern), func.lower(User.email).like(pattern)))
    return q.all()


def list_users_for_admin(user: User, db: Session):
    return db.query(User).filter(User.organisation_id == user.organisation_id).all()


def create_user_for_admin(admin_user: User, user: UserCreate, db: Session):
    try:
        organisation = (
            db.query(Organisation)
            .filter(Organisation.organisation_id == admin_user.organisation_id)
            .with_for_update()
            .one()
        )
    except NoResultFound:
        raise HTTPException(INTERNAL_SERVER_ERROR, "Organisation configuration not found")

    active_user_count = (
        db.query(User)
        .filter(User.organisation_id == organisation.organisation_id, User.active == True)
        .count()
    )

    allowed_users = organisation.max_users + math.floor(
        organisation.max_users * organisation.grace_percent / 100
    )

    if active_user_count >= allowed_users:
        raise HTTPException(
            status_code=FORBIDDEN,
            detail=f"User limit reached ({active_user_count}/{allowed_users} active users)",
        )

    new_user = create_user(db=db, user_data=user, organisation_id=organisation.organisation_id)

    log_audit(
        db,
        log_type="admin",
        action="USER_CREATED",
        organisation_id=organisation.organisation_id,
        actor_user_id=admin_user.user_id,
        actor_name=f"{admin_user.fname} {admin_user.lname}",
        extra={"user_id": str(new_user.user_id)},
    )

    return new_user


def deactivate_user(user: User, admin_user: User, db: Session):
    user.active = False
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="USER_DEACTIVATED",
        organisation_id=admin_user.organisation_id,
        actor_user_id=admin_user.user_id,
        actor_name=f"{admin_user.fname} {admin_user.lname}",
        extra={"user_id": str(user.user_id)},
    )

    return {"message": "Deactivated"}


def activate_user(user: User, admin_user: User, db: Session):
    user.active = True
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="USER_ACTIVATED",
        organisation_id=admin_user.organisation_id,
        actor_user_id=admin_user.user_id,
        actor_name=f"{admin_user.fname} {admin_user.lname}",
        extra={"user_id": str(user.user_id)},
    )

    return {"message": "Activated"}


def reset_user_password(user: User, payload, admin_user: User, db: Session):
    if not user:
        raise HTTPException(status_code=NOT_FOUND, detail="User not found")

    if user.organisation_id != admin_user.organisation_id:
        raise HTTPException(status_code=FORBIDDEN, detail="User not in organisation")

    from app.services.authentication_service import get_password_hash

    validate_password(payload.new_password)
    user.password = get_password_hash(payload.new_password)

    try:
        db.commit()
    except Exception:
        db.rollback()
        raise

    log_audit(
        db,
        log_type="admin",
        action="PASSWORD_RESET",
        organisation_id=admin_user.organisation_id,
        actor_user_id=admin_user.user_id,
        actor_name=f"{admin_user.fname} {admin_user.lname}",
        extra={"user_id": str(user.user_id)},
    )

    return {"message": "Password reset"}


def get_pending_requests(user: User, db: Session):
    require_role(user, "org_owner")

    requests = (
        db.query(ElevationRequest)
        .join(User, ElevationRequest.requestor_id == User.user_id)
        .filter(User.organisation_id == user.organisation_id, ElevationRequest.status == "pending")
        .all()
    )

    return [
        {
            "request_id": str(r.request_id),
            "requestor_id": str(r.requestor_id),
            "scopes": r.requested_scopes,
            "duration": r.requested_duration_minutes,
            "requested_at": r.requested_at,
        }
        for r in requests
    ]


def get_active_elevations(user: User, db: Session):
    require_role(user, "org_admin", "org_owner")
    now = datetime.now(timezone.utc)

    db.query(AdminElevation).filter(
        AdminElevation.user_id == user.user_id,
        AdminElevation.active == True,
        AdminElevation.expires_at <= now,
    ).update({"active": False}, synchronize_session=False)
    db.commit()

    elevations = (
        db.query(AdminElevation)
        .filter(
            AdminElevation.user_id == user.user_id,
            AdminElevation.active == True,
            AdminElevation.expires_at > now,
        )
        .all()
    )

    return [
        {"elevation_id": str(e.elevation_id), "user_id": str(e.user_id), "scopes": e.scopes, "expires_at": e.expires_at}
        for e in elevations
    ]


def list_admin_elevations(user: User, db: Session):
    require_role(user, "org_owner")

    elevations = (
        db.query(AdminElevation)
        .join(User, User.user_id == AdminElevation.user_id)
        .filter(User.organisation_id == user.organisation_id, AdminElevation.active.is_(True))
        .all()
    )

    return [
        {"elevation_id": str(e.elevation_id), "user_id": str(e.user_id), "scopes": e.scopes, "expires_at": e.expires_at}
        for e in elevations
    ]


# ---------------------------------------------------------------------------
# Custom report format management
# ---------------------------------------------------------------------------

def add_custom_report_format_to_organisation(custom_report_format_id: str, user: User, db: Session):
    organisation = db.query(Organisation).filter_by(organisation_id=user.organisation_id).first()
    if not organisation:
        raise HTTPException(NOT_FOUND, "Organisation not found")

    custom_report_format = db.query(CustomReportFormat).filter_by(custom_format_id=custom_report_format_id).first()
    if not custom_report_format:
        raise HTTPException(NOT_FOUND, "Custom report format not found")

    if custom_report_format not in organisation.custom_report_formats:
        organisation.custom_report_formats.append(custom_report_format)
        db.commit()

    log_audit(
        db,
        log_type="admin",
        action="CUSTOM_REPORT_FORMAT_ADDED_TO_ORG",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"custom_report_format_id": str(custom_report_format_id)},
    )

    return {"message": "Custom report format added to organisation"}


def remove_custom_report_format_from_organisation(custom_report_format_id: str, user: User, db: Session):
    organisation = db.query(Organisation).filter_by(organisation_id=user.organisation_id).first()
    if not organisation:
        raise HTTPException(NOT_FOUND, "Organisation not found")

    custom_report_format = db.query(CustomReportFormat).filter_by(custom_format_id=custom_report_format_id).first()
    if not custom_report_format:
        raise HTTPException(NOT_FOUND, "Custom report format not found")

    if custom_report_format not in organisation.custom_report_formats:
        raise HTTPException(BAD_REQUEST, "This report format is not assigned to this organisation")

    organisation.custom_report_formats.remove(custom_report_format)
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="CUSTOM_REPORT_FORMAT_REMOVED_FROM_ORG",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"custom_report_format_id": str(custom_report_format_id)},
    )

    return {"message": "Custom report format removed from organisation"}


def add_custom_report_format_to_user_group(user_group_id: str, custom_report_format_id: str, user: User, db: Session):
    user_group = db.query(UserGroup).filter_by(user_group_id=user_group_id).first()
    if not user_group:
        raise HTTPException(NOT_FOUND, "User group not found")

    if user_group.organisation_id != user.organisation_id:
        raise HTTPException(FORBIDDEN, "User group not in organisation")

    custom_report_format = db.query(CustomReportFormat).filter_by(custom_format_id=custom_report_format_id).first()
    if not custom_report_format:
        raise HTTPException(NOT_FOUND, "Custom report format not found")

    if custom_report_format not in user_group.custom_report_formats:
        user_group.custom_report_formats.append(custom_report_format)
        db.commit()

        log_audit(
            db,
            log_type="admin",
            action="CUSTOM_REPORT_FORMAT_ADDED_TO_USER_GROUP",
            organisation_id=user.organisation_id,
            actor_user_id=user.user_id,
            actor_name=f"{user.fname} {user.lname}",
            extra={"user_group_id": str(user_group_id), "custom_report_format_id": str(custom_report_format_id)},
        )

    return {"message": "Custom report format added to user group"}


def create_user_group_admin(user_group_data: UserGroupCreate, admin_user: User, db: Session):
    new_user_group = UserGroup(
        name=user_group_data.name,
        description=user_group_data.description,
        organisation_id=admin_user.organisation_id,
    )
    db.add(new_user_group)
    db.commit()
    db.refresh(new_user_group)
    return new_user_group


def remove_custom_report_format_from_user_group(user_group_id: str, custom_report_format_id: str, user: User, db: Session):
    user_group = db.query(UserGroup).filter_by(user_group_id=user_group_id).first()
    if not user_group:
        raise HTTPException(NOT_FOUND, "User group not found")

    if user_group.organisation_id != user.organisation_id:
        raise HTTPException(FORBIDDEN, "User group not in organisation")

    custom_report_format = db.query(CustomReportFormat).filter_by(custom_format_id=custom_report_format_id).first()
    if not custom_report_format:
        raise HTTPException(NOT_FOUND, "Custom report format not found")

    if custom_report_format not in user_group.custom_report_formats:
        raise HTTPException(BAD_REQUEST, "This report format is not assigned to this user group")

    user_group.custom_report_formats.remove(custom_report_format)
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="CUSTOM_REPORT_FORMAT_REMOVED_FROM_USER_GROUP",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        extra={"user_group_id": str(user_group_id), "custom_report_format_id": str(custom_report_format_id)},
    )

    return {"message": "Custom report format removed from user group"}


def set_users_user_group_admin(user_id: str, user_group_id: str, admin_user: User, db: Session):
    target_user = db.query(User).filter_by(user_id=user_id).first()
    if not target_user:
        raise HTTPException(NOT_FOUND, "User not found")

    user_group = db.query(UserGroup).filter_by(user_group_id=user_group_id).first()
    if not user_group:
        raise HTTPException(NOT_FOUND, "User group not found")

    if user_group.organisation_id != admin_user.organisation_id:
        raise HTTPException(FORBIDDEN, "User group does not belong to the organisation")

    target_user.user_group_id = user_group.user_group_id
    db.commit()

    log_audit(
        db,
        log_type="admin",
        action="USER_SET_USER_GROUP",
        organisation_id=admin_user.organisation_id,
        actor_user_id=admin_user.user_id,
        actor_name=f"{admin_user.fname} {admin_user.lname}",
        extra={"user_id": str(user_id), "user_group_id": str(user_group_id)},
    )

    return {"message": "User's user group set successfully"}


def get_admin_by_id(user_id: str, db: Session):
    """Returns a user who has an admin-level role (org_admin or org_owner)."""
    user = db.query(User).filter_by(user_id=user_id).first()
    if not user or user.role not in ("org_admin", "org_owner"):
        raise HTTPException(NOT_FOUND, "Admin user not found")
    return user


def get_custom_report_formats(user: User, db: Session):
    custom_report_formats = db.query(CustomReportFormat).all()

    log_audit(
        db,
        log_type="admin",
        action="VIEWED_CUSTOM_REPORT_FORMATS",
        organisation_id=user.organisation_id,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
    )

    return custom_report_formats
