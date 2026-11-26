# app/models/storage_browser.py

from app.schemas.schemas_imports import *

class CredentialRequest(BaseModel):
    scope: str
    permissions: list[str]