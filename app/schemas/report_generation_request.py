# app/schemas/report_generation_request.py

from app.schemas.schemas_imports import *

class ReportGenerationRequest(BaseModel):
    custom_report_format_id: UUID
    textinput_ids:Annotated[List[UUID], Field(min_length = 1, max_length = 3)]
    user_id: UUID
    patient_id: UUID
