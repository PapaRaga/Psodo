# app/schemas/user_group.py
from app.schemas.schemas_imports import *

class UserGroupCreate(BaseModel):
    name: str
    description: Optional[str] = None
    organisation_id: UUID


class UserGroupResponse(BaseModel):
    user_group_id: UUID
    name: str
    description: Optional[str] = None
    organisation_id: UUID
    user_group_custom_report_formats: Optional[List[UUID]] = None

    model_config = ConfigDict(from_attributes=True)