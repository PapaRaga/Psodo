# app/schemas/custom_report_format.py
from app.schemas.schemas_imports import *

class CustomReportFormatCreate(BaseModel):
    title: str
    description: str
    cover_page_info: str
    sections: str
    createdby_id: UUID
    organisation_id: Optional[UUID] = None
    user_group_id: Optional[UUID] = None
    default: Optional[bool] = False


class CustomReportFormatResponse(BaseModel):
    custom_format_id: UUID
    title: str
    description: str
    cover_page_info: str
    sections: str
    empty_payload: str
    template: str
    createdby_id: UUID
    default: bool
    organisation_id: Optional[UUID] = None
    user_group_id: Optional[UUID] = None

    model_config = {"from_attributes": True}

class CustomReportFormatUpdate(BaseModel):
    custom_format_id: Optional[UUID] = None
    title: Optional[str] = None
    description: Optional[str] = None
    cover_page_info: Optional[str] = None
    sections: Optional[str] = None
    user_group_id: Optional[UUID] = None
    organisation_id: Optional[UUID] = None