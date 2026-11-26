# app/routes/report_routes.py
from app.routes.routes_imports import *
from app.models import Report
from app.services.audit_service import log_audit
from app.services.admin_service import require_user
import os


router = APIRouter(prefix="/reports", tags=["reports"])

@router.post("/", response_model=ReportResponse, status_code=CREATED)
def create_report_route(response: Response, report: ReportCreate, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)


    return create_report(
        db, 
        report, 
        endpoint="/reports/", 
        action="POST", 
        detail="CREATED_REPORT"
    )

@router.get("/{report_id}", response_model=ReportResponse)
def get_report_route(response: Response, report_id: UUID, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)
    return get_report_by_id(
        db, 
        report_id, 
        endpoint="/reports/", 
        action="GET", 
        detail="ACCESSED_REPORT", 
        user_id=user.user_id
    )

@router.get("/{report_id}/file/{file_type}")
def get_report_file_route(
    response: Response,
    report_id: str,
    file_type: str,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    if file_type not in ["pdf", "markdown", "docx"]:
        raise HTTPException(status_code=BAD_REQUEST, detail="Invalid file type requested.")

    # Only query using authenticated user
    report = (
        db.query(Report)
        .filter_by(report_id=report_id, user_id=user.user_id)
        .first()
    )

    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found.")

    if file_type == "pdf":
        filepath = report.pdf_filepath
    elif file_type == "markdown":
        filepath = report.markdown_filepath
    else:
        filepath = report.docx_filepath

    if not filepath:
        raise HTTPException(
            status_code=NOT_FOUND,
            detail=f"No {file_type.upper()} file available for this report."
        )

    storage: StorageProvider = get_storage()

    try:
        file_stream = storage.retrieve_file(filepath)
    except Exception as e:
        raise HTTPException(status_code=INTERNAL_SERVER_ERROR, detail=str(e))

    content_type, _ = mimetypes.guess_type(filepath)
    filename = filepath.split("/")[-1]

    log_audit(
        db,
        log_type="user",
        action=f"DOWNLOADED_{file_type.upper()}_REPORT_FILE",
        endpoint=f"/reports/{report_id}/file/{file_type}",
        actor_user_id=user.user_id,
        item_id=report_id,
        item_name=report.filename,
    )

    return StreamingResponse(
        file_stream,
        media_type=content_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@router.post("/transform-markdown/{report_id}/file/{file_type}", response_model=ReportResponse, status_code=OK)
def transform_markdown_report(response: Response, report_id: UUID, file_type: str, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)

    if file_type != "pdf" and file_type != "docx":
        raise HTTPException(status_code=NOT_FOUND, detail=f"No {file_type.upper()} file available for this report.")
    
    user = get_current_user_from_token(response, token, db)

    return transform_markdown_file(
        db, 
        report_id, 
        file_type, 
        endpoint=f"/reports/transform-markdown/{report_id}/file/{file_type}", 
        action="POST", 
        detail=f"TRANSFORMED_MARKDOWN_TO_{file_type.upper()}", 
        user_id=user.user_id
    )

# ask zane abou the {user_id} thing. is it not dangerous to pass user_id from frontend
@router.put("/{report_id}/file/{file_type}/rename-file",
    response_model=ReportResponse,
    status_code=OK
)
def rename_report_file_name(
    response: Response,
    report_id: UUID,
    new_filename: str,
    file_type: str,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):
    validate_token(response, token)

    storage: StorageProvider = get_storage()

    user = get_current_user_from_token(response, token, db)

    # Validate file type
    if file_type not in ["pdf", "markdown", "docx"]:
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail=f"Unsupported file_type '{file_type}'"
        )

    # Only allow access to user's own reports
    report = (
        db.query(Report)
        .filter(
            Report.report_id == report_id,
            Report.user_id == user.user_id
        )
        .first()
    )

    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found")

    # Select existing filepath
    if file_type == "pdf":
        filepath = report.pdf_filepath
    elif file_type == "markdown":
        filepath = report.markdown_filepath
    else:
        filepath = report.docx_filepath

    if not filepath:
        raise HTTPException(
            status_code=NOT_FOUND,
            detail=f"No {file_type.upper()} file exists for this report"
        )
    
    print(f"DEBUG filepath from DB: {filepath}")
    print(f"DEBUG new_filename from query: {new_filename}")

    # Rename in storage
    new_path = storage.rename_file(
        old_filepath=filepath,
        new_filename=new_filename,
        file_type=file_type,
        org_id=user.organisation_id,
        user_id=user.user_id,
        category="reports"
    )

    # Update DB path
    if file_type == "pdf":
        report.pdf_filepath = new_path
    elif file_type == "markdown":
        report.markdown_filepath = new_path
    else:
        report.docx_filepath = new_path

    report.filename = new_filename

    db.commit()
    db.refresh(report)

    log_audit(
        db,
        log_type="user",
        action=f"RENAMED_{file_type.upper()}_REPORT_FILE",
        endpoint=f"/reports/{report_id}/file/{file_type}/rename-file",
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=report_id,
        item_name=report.filename,
    )

    return report

@router.patch("/{report_id}/rename", response_model=ReportResponse)
def rename_report(
    response: Response,
    report_id: UUID,
    payload: ReportRename,
    db: Session = Depends(get_db),
    current_user = Depends(require_user),
    token = Depends(get_token)
):
    
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    storage: StorageProvider = get_storage()

    report = (
        db.query(Report)
        .filter(
            Report.report_id == report_id,
            Report.user_id == current_user.user_id
        )
        .first()
    )

    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found")

    new_name = payload.filename.strip()
    current_name = os.path.splitext(report.filename or "")[0]

    if not new_name:
        raise HTTPException(status_code=BAD_REQUEST, detail="Filename cannot be empty")
    
    if new_name == current_name:
        # nothing changed -> return filename without extension
        report_copy = report.__dict__.copy()
        report_copy['filename'] = os.path.splitext(report.filename)[0]
        return report_copy

    try:
        # Rename PDF if it exists
        if report.pdf_filepath:
            report.pdf_filepath = storage.rename_file(
                old_filepath=report.pdf_filepath,
                new_filename=new_name,
                file_type="pdf",
                user_id=report.user_id,
                org_id=current_user.organisation_id,
                category="reports"
            )

        # Rename Markdown if it exists
        if report.markdown_filepath:
            report.markdown_filepath = storage.rename_file(
                old_filepath=report.markdown_filepath,
                new_filename=new_name,
                file_type="markdown",
                user_id=report.user_id,
                org_id=user.organisation_id,
                category="reports"
            )

        # Rename DOCX if it exists
        if report.docx_filepath:
            report.docx_filepath = storage.rename_file(
                old_filepath=report.docx_filepath,
                new_filename=new_name,
                file_type="docx",
                user_id=report.user_id,
                org_id=user.organisation_id,
                category="reports"
            )

    except Exception as e:
        raise HTTPException(status_code=INTERNAL_SERVER_ERROR, detail=f"MinIO rename failed: {str(e)}")

    # Update display name after successful renames
    report.filename = new_name

    db.commit()
    db.refresh(report)

    return report
