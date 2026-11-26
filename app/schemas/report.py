# app/schemas/report.py
from app.schemas.schemas_imports import *

class ReportCreate(BaseModel):
    user_id: UUID
    custom_reportformat_id: Optional[UUID] = None # optional temporarily
    patient_id: UUID         
    text_input_ids: Optional[List[UUID]] = []
    audio_input_ids: Optional[List[UUID]] = []  
    markdown_filepath: Optional[str] = None
    filename: Optional[str] = None

class ReportResponse(BaseModel):
    report_id: UUID
    user_id: UUID
    custom_reportformat_id: Optional[UUID] = None # optional temporarily
    patient_id: UUID         
    pdf_filepath: Optional[str] = None
    markdown_filepath: Optional[str] = None
    docx_filepath: Optional[str] = None
    filename: Optional[str] = None

    model_config = {"from_attributes": True}

class ReportUpdate(BaseModel):
    new_content: str

class ReportRename(BaseModel):
    filename: str
