# app/services/chatbot/intent_router.py
from app.services.chatbot import handlers
from app.services.services_imports import *

INTENT_HANDLER_MAP = {
    "count_reports_for_patient": handlers.handle_count_reports,
    "list_reports_for_patient": handlers.handle_list_reports,
    "get_dob_for_patient": handlers.handle_get_dob,
    "get_phone_for_patient": handlers.handle_get_phone,
    "get_email_for_patient": handlers.handle_get_email,
    "get_patient_for_report": handlers.handle_get_patient_for_report,
    "ask_question_about_document": handlers.handle_ask_question_about_document,
    "conversation": handlers.handle_conversation,
    "domain_question": handlers.handle_domain_question,
}
# future intents based on customer discussion: 
# - ask about textinputs, 
# - ask about last meeting with patient 
# - ask general questions about patients (attempts to retrieve from associated files)

# this file maps intent names -> handler functions.

async def route_intent(
    intent: str,
    parsed: dict,
    db: Session,
    state: ConversationState,
    request: Request,
    llm_runner,
    user_id: UUID
) -> str:

    handler = INTENT_HANDLER_MAP.get(intent)

    if not handler:
        return "I’m sorry, I couldn’t answer that yet."

    # Call handler with consistent signature
    result = await handler(
        parsed=parsed,
        db=db,
        state=state,
        request=request,
        llm_runner=llm_runner,
        intent=intent,
        user_id=user_id
    )
    
    if isinstance(result, dict):
        return result.get("text", "")
    
    return result

def detect_confirmation(text: str) -> str | None:
    text = text.strip().lower()

    yes_words = {"yes", "yeah", "yep", "correct", "right"}
    no_words = {"no", "nope", "wrong", "incorrect"}

    if text in yes_words:
        return "yes"

    if text in no_words:
        return "no"

    return None
