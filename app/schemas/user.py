# app/schemas/user.py
from app.schemas.schemas_imports import *

class UserCreate(BaseModel):
    fname: str
    lname: str
    username: str
    email: EmailStr
    password: str
    user_group_id: Optional[UUID] = None

class UserResponse(BaseModel):
    user_id: UUID
    fname: str
    lname: str
    username: str
    email: EmailStr
    organisation_id: UUID
    active: bool
    user_group_id: Optional[UUID] = None
    role: str  # "super_admin" | "org_admin" | "org_owner" | "user"

    model_config = ConfigDict(from_attributes=True)
