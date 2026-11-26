from app.routes.routes_imports import *
from app.models.report import Report
import io
from app.schemas.report import ReportUpdate
from app.services.file_sanity_service import check_file_sanity

router = APIRouter()

@router.get("/reports/{report_id}/edit")
def get_report_content(response: Response, report_id: UUID, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)
    report = db.query(Report).filter(Report.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found.")
    if not report.markdown_filepath:
        raise HTTPException(status_code=NOT_FOUND, detail="Markdown file not found for this report.")

    storage: StorageProvider = get_storage()
    try:
        file_obj = storage.retrieve_file(report.markdown_filepath)
        content = file_obj.read().decode("utf-8")
        file_obj.close()
        return {"content": content}
    except Exception as e:
        print("MinIO error:", e)
        raise HTTPException(status_code=500, detail=str(e))
    

@router.put("/reports/{report_id}/save")
def save_report(response: Response, report_id: UUID, payload: ReportUpdate, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)
    new_content = payload.new_content

    report: Report = db.query(Report).filter(Report.report_id == report_id).first()
    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found.")

    file_buffer = io.BytesIO(new_content.encode("utf-8"))
    file_buffer.seek(0)

    check_file_sanity(file_buffer, report.filename)

    storage: StorageProvider = get_storage()

    file_buffer.seek(0)
    storage.replace_file(
        org_id=user.organisation_id,
        user_id=user.user_id,
        file_type="markdown",
        filename=report.filename,
        category="reports",
        file_buffer=file_buffer,
    )

    if report.docx_filepath:
        transform_markdown_file(
            db=db,
            report_id=report.report_id,
            file_type="docx",
            endpoint=f"/reports/{report_id}/save",
            action="PUT",
            detail="SAVE_REPORT",
            user_id=user.user_id
        )

    if report.pdf_filepath:
        transform_markdown_file(
            db=db,
            report_id=report.report_id,
            file_type="pdf",
            endpoint=f"/reports/{report_id}/save",
            action="PUT",
            detail="SAVE_REPORT",
            user_id=user.user_id
        )

    db.commit()
    return {"message": "Report saved successfully"}