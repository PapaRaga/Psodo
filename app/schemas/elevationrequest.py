# app/schemas/elevationrequest.py
from app.schemas.schemas_imports import *


class ElevationRequestBody(BaseModel):
    scopes: List[str]
    duration_minutes: int