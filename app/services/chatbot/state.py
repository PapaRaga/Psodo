# app/services/chatbot/state.py
from app.services.services_imports import *

# Role: Conversation Memory Manager
# 
# Right now your state mutations are scattered everywhere.
# 
# This file centralizes them.
# 
# Responsibilities:
# - Store last patient
# - Store last reports
# - Store pending clarification
# - Clear resolution when confirmed


class ConversationState:
    def __init__(self):
        self.last_intent: str | None = None
        self.last_patient_id: int | None = None
        self.last_patient_name: str | None = None
        self.last_report_ids: list[int] = []
        self.last_report_filenames: list[str] = []

        # Confirmation system
        self.pending_confirmation: dict | None = None
        self.confirmed_entity: dict | None = None


def resolve_followup_intent(intent, state):
    if intent != "unknown":
        return intent

    # User said something like "list them"
    if state.last_patient_id:
        if state.last_intent == "count_reports_for_patient":
            return "list_reports_for_patient"

        if state.last_intent == "list_reports_for_patient":
            return "list_reports_for_patient"

    return "unknown"