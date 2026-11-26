# app/schemas/chatbot.py
from app.schemas.schemas_imports import *

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    answer: str