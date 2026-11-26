# app/schemas/generation_status.py
from app.schemas.schemas_imports import *

class CreateGenerationStatus(BaseModel):
    owner_id: UUID

class GenerationStatusResponse(BaseModel):
    progress_numerator: int
    progress_denominator: int


    model_config = ConfigDict(from_attributes=True)