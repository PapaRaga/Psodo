# app/schemas/input.py
from app.schemas.schemas_imports import *


class InputCreate(BaseModel):
    owner_id: UUID
    input_type: str          # "text" or "audio"
    filename: str
    filepath: str
    # text-only
    content: Optional[str] = None
    source_input_id: Optional[UUID] = None
    # audio-only
    duration: Optional[float] = None
    filetype: Optional[str] = None   # "mp3" | "m4a"
    # optional patient link
    patient_id: Optional[UUID] = None


class InputResponse(BaseModel):
    input_id: UUID
    input_type: str
    filename: str
    filepath: str
    timestamp: datetime
    owner_id: UUID
    content: Optional[str] = None
    duration: Optional[float] = None
    filetype: Optional[str] = None
    source_input_id: Optional[UUID] = None
    patient_id: Optional[UUID] = None

    model_config = {"from_attributes": True}

class ImportInput(BaseModel):
    bucket: str
    key: str
