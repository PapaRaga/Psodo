# app/routes/user_routes.py

from app.routes.routes_imports import *
from app.models.organisation import Organisation
from app.models.user import User as UserModel

router = APIRouter(prefix="/users", tags=["users"])

# -------------------------
# CURRENT USER INFO
# -------------------------

@router.get("/me", response_model=UserResponse)
def get_current_user_route(
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return get_user_by_id(
        db,
        user.user_id,
        "/users/me",
        "GET",
        "ACCESSED_USER"
    )


# -------------------------
# REPORTS
# -------------------------

@router.get("/me/reports", response_model=List[ReportResponse])
def get_user_reports(
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return get_reports_by_user_id(
        db,
        user.user_id,
        "/users/me/reports",
        "GET",
        "ACCESSED_USER_REPORTS"
    )


@router.get("/me/reports/search", response_model=List[ReportResponse])
def search_report_route(
    response: Response,
    q: str = Query(..., description="Search words"),
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return search_report(
        db,
        q,
        user.user_id,
        "/users/me/reports/search",
        "GET",
        "SEARCHED_REPORTS"
    )


# -------------------------
# PATIENTS
# -------------------------

@router.get("/me/patients", response_model=List[PatientResponse])
def get_user_patients(
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return get_patients_by_user_id(
        db,
        user.user_id,
        "/users/me/patients",
        "GET",
        "ACCESSED_USER_PATIENTS"
    )


@router.patch("/me/patients/modify/{patient_id}", response_model=PatientResponse)
def modify_patient_route(
    response: Response,
    patient_id: UUID,
    patient: PatientUpdate,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return modify_patient(
        db,
        patient_id,
        patient,
        user.user_id,
        f"/users/me/patients/{patient_id}",
        "PATCH",
        "MODIFIED_PATIENT"
    )


@router.delete("/me/patients/{patient_id}", status_code=NO_CONTENT)
def delete_patient_route(
    response: Response,
    patient_id: UUID,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return delete_patient(
        db,
        patient_id,
        user.user_id,
        f"/users/me/patients/{patient_id}",
        "DELETE",
        "DELETED_PATIENT"
    )


@router.get("/me/patients/search", response_model=List[PatientResponse])
def search_patient_route(
    response: Response,
    q: str = Query(..., description="Search words"),
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return search_patient(
        db,
        q,
        user.user_id,
        "/users/me/patients/search",
        "GET",
        "SEARCHED_PATIENTS"
    )


# -------------------------
# CUSTOM REPORT FORMATS
# -------------------------

@router.get("/me/custom_report_formats", response_model=List[CustomReportFormatResponse])
def get_user_custom_report_formats(
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return get_custom_report_formats_by_user_id(
        db,
        user.user_id,
        "/users/me/custom_report_formats",
        "GET",
        "ACCESSED_USER_CUSTOM_REPORT_FORMATS"
    )


@router.patch("/me/custom_report_formats/{format_id}", response_model=CustomReportFormatResponse)
def modify_custom_report_format_route(
    response: Response,
    format_id: UUID,
    custom_report_format: CustomReportFormatUpdate,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return modify_custom_report_format(
        db,
        user.user_id,
        format_id,
        custom_report_format,
        f"/users/me/custom_report_formats/{format_id}",
        "PATCH",
        "MODIFIED_CUSTOM_REPORT_FORMAT"
    )


@router.delete("/me/custom_report_formats/{format_id}", status_code=NO_CONTENT)
def delete_custom_report_format_route(
    response: Response,
    format_id: UUID,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return delete_custom_report_format(
        db,
        format_id,
        user.user_id,
        f"/users/me/custom_report_formats/{format_id}",
        "DELETE",
        "DELETED_CUSTOM_REPORT_FORMAT"
    )


@router.get("/me/report_formats/search", response_model=List[CustomReportFormatResponse])
def search_report_format_route(
    response: Response,
    q: str = Query(..., description="Search words"),
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return search_report_format(
        db,
        q,
        user.user_id,
        "/users/me/report_formats/search",
        "GET",
        "SEARCHED_REPORT_FORMATS"
    )


# -------------------------
# INPUTS
# -------------------------

@router.get("/me/inputs", response_model=List[InputResponse])
def get_user_inputs(
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return get_inputs_by_user_id(
        db,
        user.user_id,
        "/users/me/inputs",
        "GET",
        "ACCESSED_USER_INPUTS"
    )


@router.get("/me/inputs/search", response_model=List[InputResponse])
def search_notes_route(
    response: Response,
    q: str = Query(..., description="Search words"),
    db: Session = Depends(get_db),
    token = Depends(get_token)
):

    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    return search_notes(
        db,
        q,
        user.user_id,
        "/users/me/inputs/search",
        "GET",
        "SEARCHED_NOTES"
    )