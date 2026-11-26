# app/schemas/patient.py
from app.schemas.schemas_imports import *
from app.schemas.input import InputResponse
from app.schemas.user import UserResponse
from app.schemas.report import ReportResponse

class PatientCreate(BaseModel):
    fname: str
    lname: str
    dob: date
    patient_phone_number: Optional[str] = None
    patient_email_address: Optional[str] = None
    diagnosis: Optional[str] = None
    insurance: Optional[str] = None
    employer_name: Optional[str] = None
    employer_phone_number: Optional[str] = None
    employer_company_name: Optional[str] = None
    prior_occupation_to_incident: Optional[str] = None
    owner_id: UUID

class PatientResponse(BaseModel):
    patient_id: UUID
    fname: str
    lname: str
    dob: date
    patient_phone_number: Optional[str] = None
    patient_email_address: Optional[str] = None
    diagnosis: Optional[str] = None
    insurance: Optional[str] = None
    employer_name: Optional[str] = None
    employer_phone_number: Optional[str] = None
    employer_company_name: Optional[str] = None
    prior_occupation_to_incident: Optional[str] = None
    owner_id: UUID
    inputs: list[InputResponse] = []

    model_config = ConfigDict(from_attributes=True)

class PatientResponseWithOwner(PatientResponse):
    owner: UserResponse

class PatientResponseWithReports(PatientResponse):
    reports: list[ReportResponse] = []

class PatientUpdate(BaseModel):
    patient_id: Optional[UUID] = None
    fname: Optional[str] = None
    lname: Optional[str] = None
    dob: Optional[date] = None
    patient_phone_number: Optional[str] = None
    patient_email_address: Optional[str] = None
    diagnosis: Optional[str] = None
    insurance: Optional[str] = None
    employer_name: Optional[str] = None
    employer_phone_number: Optional[str] = None
    employer_company_name: Optional[str] = None
    prior_occupation_to_incident: Optional[str] = None