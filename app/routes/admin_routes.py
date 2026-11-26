# app/routes/admin_routes.py
from typing import Annotated
from app.routes.routes_imports import *


router = APIRouter(prefix="/admins", tags=["admins"])
logger = logging.getLogger("admin_routes")


@router.get("/me", response_model=UserResponse)
def get_current_admin(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    return user


@router.post("/request-elevation")
def request_elevation(
    body: ElevationRequestBody,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return request_elevation_service(user, body, db)


@router.post("/reject-elevation/{request_id}")
def reject_elevation(
    request_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return reject_elevation_service(user, request_id, db)


@router.post("/approve-elevation/{request_id}")
def approve_elevation(
    request_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return approve_elevation_service(user, request_id, db)


@router.post("/revoke-elevation/{elevation_id}")
def revoke_elevation(
    elevation_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return revoke_elevation_service(user, elevation_id, db)


@router.get("/users/search", response_model=List[UserResponse])
def search_users_admin(
    q: str = Query(..., description="Search words"),
    response: Response = None,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    return search_users_for_admin(user, q, db)


@router.get("/users", response_model=List[UserResponse])
def list_users_admin(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    return list_users_for_admin(user, db)


@router.post("/users", response_model=UserResponse, status_code=CREATED)
def create_user_admin(
    user_data: UserCreate,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["USER_MANAGEMENT"], db)
    return create_user_for_admin(user, user_data, db)


@router.api_route("/users/{user_id}/deactivate", methods=["PUT", "PATCH"])
def deactivate_user(
    user_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    admin_user = get_current_user_from_token(response, token, db)
    require_role(admin_user, "org_admin", "org_owner", "super_admin")
    check_elevation(admin_user, ["USER_DEACTIVATION"], db)

    target = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")
    if target.organisation_id != admin_user.organisation_id:
        raise HTTPException(FORBIDDEN, "User not in organisation")

    return deactivate_user_service(target, admin_user, db)


@router.api_route("/users/{user_id}/activate", methods=["PUT", "PATCH"])
def activate_user(
    user_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    admin_user = get_current_user_from_token(response, token, db)
    require_role(admin_user, "org_admin", "org_owner", "super_admin")
    check_elevation(admin_user, ["USER_ACTIVATION"], db)

    target = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")
    if target.organisation_id != admin_user.organisation_id:
        raise HTTPException(FORBIDDEN, "User not in organisation")

    return activate_user_service(target, admin_user, db)


class PasswordResetRequest(BaseModel):
    new_password: Annotated[str, Field(..., min_length=12)]


@router.api_route("/users/{user_id}/reset-password", methods=["POST", "PATCH"])
def reset_user_password(
    user_id: UUID,
    payload: PasswordResetRequest,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    admin_user = get_current_user_from_token(response, token, db)
    require_role(admin_user, "org_admin", "org_owner", "super_admin")
    check_elevation(admin_user, ["PASSWORD_RESET"], db)

    target = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")
    return reset_user_password_service(target, payload, admin_user, db)


@router.get("/pending-elevation-requests")
def get_pending_requests(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return get_pending_requests_service(user, db)


@router.get("/active-elevation-requests/")
def get_active_elevations(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    return get_active_elevations_service(user, db)


@router.get("/elevations")
def list_admin_elevations(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    return list_admin_elevations_service(user, db)


@router.api_route("/organisation/custom-report-formats/{custom_report_format_id}", methods=["PUT", "PATCH"])
def add_custom_report_format_to_organisation(
    custom_report_format_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["ORG_MANAGEMENT"], db)
    return add_custom_report_format_to_organisation_service(custom_report_format_id, user, db)


@router.delete("/organisation/custom-report-formats/{custom_report_format_id}")
def remove_custom_report_format_from_organisation(
    custom_report_format_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["ORG_MANAGEMENT"], db)
    return remove_custom_report_format_from_organisation_service(custom_report_format_id, user, db)


@router.api_route("/user-groups/{user_group_id}/custom-report-formats/{custom_report_format_id}", methods=["PUT", "PATCH"])
def add_custom_report_format_to_user_group(
    user_group_id: UUID,
    custom_report_format_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["ORG_MANAGEMENT"], db)
    return add_custom_report_format_to_user_group_service(user_group_id, custom_report_format_id, user, db)


@router.post("/user-groups", response_model=UserGroupResponse, status_code=CREATED)
def create_user_group_admin(
    user_group_data: UserGroupCreate,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["USER_MANAGEMENT"], db)
    return create_user_group_admin_service(user_group_data, user, db)


@router.delete("/user-groups/{user_group_id}/custom-report-formats/{custom_report_format_id}")
def remove_custom_report_format_from_user_group(
    user_group_id: UUID,
    custom_report_format_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["ORG_MANAGEMENT"], db)
    return remove_custom_report_format_from_user_group_service(user_group_id, custom_report_format_id, user, db)


@router.api_route("/users/{user_id}/set-user-group/{user_group_id}", methods=["PUT", "PATCH"])
def set_users_user_group_admin(
    user_id: UUID,
    user_group_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    check_elevation(user, ["USER_MANAGEMENT"], db)
    return set_users_user_group_admin_service(user_id, user_group_id, user, db)


@router.get("/users/groups")
def get_user_groups_admin(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")

    user_groups = (
        db.query(UserGroup)
        .filter_by(organisation_id=user.organisation_id)
        .all()
    )

    return [
        {
            "user_group_id": str(group.user_group_id),
            "name": group.name,
            "description": group.description,
        }
        for group in user_groups
    ]


@router.get("/custom-report-formats", response_model=List[CustomReportFormatResponse])
def get_organisation_custom_report_formats(
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    user = get_current_user_from_token(response, token, db)
    require_role(user, "org_admin", "org_owner", "super_admin")
    return get_custom_report_formats_service(user, db)


@router.get("/{user_id}", response_model=UserResponse)
def get_admin_by_id(
    user_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token: str = Depends(get_token),
):
    requester = get_current_user_from_token(response, token, db)
    require_role(requester, "org_admin", "org_owner", "super_admin")
    return get_admin_by_id_service(user_id, db)
