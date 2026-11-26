# app/schemas/generation_task.py
from app.schemas.schemas_imports import *

class GenerationTaskResponse(BaseModel):
    generation_task_complete: bool
    report_id: Optional[UUID] = None
    error: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
