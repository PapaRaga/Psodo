# app/services/generation_data_service.py

from app.services.services_imports import *
from app.schemas.report_generation_request import ReportGenerationRequest

def fetch_generate_data_from_db(req: ReportGenerationRequest, db: Session):
    custom_report_format = db.query(CustomReportFormat).filter_by(custom_format_id=req.custom_report_format_id).first()
    text_inputs = db.query(Input).filter(Input.input_id.in_(req.textinput_ids), Input.input_type == "text").all()
    user = db.query(User).filter_by(user_id=req.user_id).first()
    patient = db.query(Patient).filter_by(patient_id=req.patient_id).first()

    if not custom_report_format or not text_inputs or not user or not patient:
        raise HTTPException(
            status_code=NOT_FOUND,
            detail="CustomReportFormat, Input, User, or Patient not found"
        )

    return custom_report_format, text_inputs, user, patient

# Helper to safely access nested fields with default fallback
def safeget(obj, attr, default=""):
    return getattr(obj, attr, default) if obj else default