# app/schemas/setup.py
from app.schemas.schemas_imports import *


class AdminCreate(BaseModel):
    """Schema for creating an admin user"""
    fname: str
    lname: str
    username: str
    email: EmailStr
    password: str


class OrganisationSetupRequest(BaseModel):
    """Schema for setting up a new organization with owner and admin"""
    organisation_name: str
    max_users: int = 10
    grace_percent: int = 0
    owner: AdminCreate
    admin: AdminCreate


class UserCredentials(BaseModel):
    """Schema for returning user credentials"""
    user_id: UUID
    username: str
    email: EmailStr
    fname: str
    lname: str
    role: str
    password: str = None  # Only returned on creation


class OrganisationSetupResponse(BaseModel):
    """Response from organization setup containing credentials"""
    organisation_id: UUID
    organisation_name: str
    owner: UserCredentials
    admin: UserCredentials

    model_config = ConfigDict(from_attributes=True)


class AdminCreateResponse(BaseModel):
    """Response when creating a new admin"""
    user_id: UUID
    username: str
    email: EmailStr
    fname: str
    lname: str
    role: str
    password: str = None  # Only returned on creation
    organisation_id: UUID

    model_config = ConfigDict(from_attributes=True)
