# app/services/report_service.py

from app.services.services_imports import *
from app.models.report import Report
from app.models.input import Input
from app.services.transform_report_service import transform
from app.services.audit_service import log_audit
from app.services.user_service import get_user_by_id

def create_report(db: Session, report_data: ReportCreate, endpoint: str, action: str, detail: str) -> Report:
    report = Report(
        user_id=report_data.user_id,
        custom_reportformat_id=report_data.custom_reportformat_id,
        patient_id=report_data.patient_id,
        markdown_filepath=report_data.markdown_filepath,
        pdf_filepath=None,
        docx_filepath=None,
    )

    if report_data.text_input_ids:
        inputs = (
            db.query(Input)
            .filter(Input.input_id.in_(report_data.text_input_ids), Input.input_type == "text")
            .all()
        )
        report.inputs.extend(inputs)

    db.add(report)
    db.commit()
    db.refresh(report)

    user = db.query(User).filter_by(user_id=report_data.user_id).first()

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=report_data.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=report.report_id,
        item_name=report.filename,
    )

    return report


def get_report_by_id(db: Session, report_id: UUID, endpoint: str, action: str, detail: str, user_id: UUID) -> Report:
    report = (
        db.query(Report)
        .filter(Report.report_id == report_id)
        .filter(Report.user_id == user_id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found.")

    user = get_user_by_id(
        db, 
        user_id,
        "SYSTEM",
        "SYSTEM",
        "SYSTEM"
    )

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=report_id,
        item_name=report.filename,
    )

    return report


def transform_markdown_file(
    db: Session,
    report_id: UUID,
    file_type: str,
    endpoint: str,
    action: str,
    detail: str,
    user_id: UUID
) -> Report:
    if file_type not in ("pdf", "docx"):
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail="file_type must be 'pdf' or 'docx'",
        )

    report = (
        db.query(Report)
        .filter(Report.report_id == report_id)
        .first()
    )
    if not report:
        raise HTTPException(status_code=NOT_FOUND, detail="Report not found.")

    if not report.markdown_filepath:
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail="Report has no markdown file to transform.",
        )

    output_filepath = transform(
        bucket_name="psodo",
        markdown_filepath=report.markdown_filepath,
        user_id=report.user_id,
        file_type=file_type,
        db=db,
        report=report
    )

    if file_type == "pdf":
        report.pdf_filepath = output_filepath
    else:
        report.docx_filepath = output_filepath

    db.commit()
    db.refresh(report)

    user = db.query(User).filter_by(user_id=user_id).first()

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=report_id,
        item_name=report.filename,
    )

    return report
