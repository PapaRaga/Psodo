# app/schemas/organisation.py
from app.schemas.schemas_imports import *

class OrganisationCreate(BaseModel):
    organisation_name: str
    max_users: int
    grace_percent: int

class OrganisationResponse(BaseModel):
    organisation_id: UUID
    organisation_name: str
    max_users: int
    grace_percent: int
    organisation_custom_report_formats: Optional[List[UUID]] = None

    model_config = ConfigDict(from_attributes=True)

