# app/services/chatbot/handlers.py

from app.services.chatbot.resolvers import *
from app.services.services_imports import *
from sqlalchemy import inspect


# =====================================================
# PATIENT HELPERS
# =====================================================

def resolve_patient_with_confirmation(parsed, db, state, intent, user_id):
    patient = resume_confirmed_entity(state, intent, "patient", db, Patient, user_id)
    if patient:
        return patient, None

    if "patient_id" in parsed:
        patient = db.get(Patient, parsed["patient_id"])
        if not patient:
            return None, "That patient could not be found."
        return patient, None

    patient_name = parsed.get("patient_name")
    if not patient_name:
        return None, "Please provide the full patient name."

    result = resolve_patient_by_name(patient_name, db, user_id)

    if result.requires_confirmation:
        patient = result.entity
        state.pending_confirmation = {
            "entity_type": "patient",
            "entity_id": patient.patient_id,
            "intent": intent,
            "parsed": parsed,
        }
        return None, f"Did you mean {patient.fname} {patient.lname}?"

    if not result.entity:
        return None, f"Patient {patient_name} not found."

    return result.entity, None


# =====================================================
# PATIENT RELATED HANDLERS
# =====================================================

async def handle_count_reports(parsed, db, state, request, llm_runner, intent, user_id):

    patient, error = resolve_patient_with_confirmation(parsed, db, state, intent, user_id)
    if error:
        return error

    reports = resolve_reports_for_patient(patient.patient_id, db, user_id)
    count = len(reports)

    state.last_patient_id = patient.patient_id
    state.last_patient_name = f"{patient.fname} {patient.lname}"
    state.last_intent = "count_reports_for_patient"

    log_audit(db, log_type="chatbot", action="COUNT REPORTS FOR PATIENT", extra={"patient_id": str(patient.patient_id), "count": count})

    return f"{patient.fname} {patient.lname} has {count} report(s)."


async def handle_list_reports(parsed, db, state, request, llm_runner, intent, user_id):

    patient, error = resolve_patient_with_confirmation(parsed, db, state, intent, user_id)
    if error:
        return error

    reports = resolve_reports_for_patient(patient.patient_id, db, user_id)
    report_list = "\n".join(f"- {r.filename}" for r in reports)

    state.last_patient_id = patient.patient_id
    state.last_patient_name = f"{patient.fname} {patient.lname}"
    state.last_intent = "list_reports_for_patient"

    log_audit(db, log_type="chatbot", action="LIST REPORTS FOR PATIENT", extra={"patient_id": str(patient.patient_id), "report_list": report_list})

    return (
        f"{patient.fname} {patient.lname} has the following reports:\n"
        f"{report_list}"
    )


async def handle_get_dob(parsed, db, state, request, llm_runner, intent, user_id):

    patient, error = resolve_patient_with_confirmation(parsed, db, state, intent, user_id)
    if error:
        return error

    if not patient.dob:
        return "No date of birth recorded."

    dob = patient.dob.strftime("%Y-%m-%d")

    state.last_patient_id = patient.patient_id
    state.last_patient_name = f"{patient.fname} {patient.lname}"
    state.last_intent = "get_dob_for_patient"

    log_audit(db, log_type="chatbot", action="GET DOB FOR PATIENT", extra={"patient_id": str(patient.patient_id), "dob": dob})

    return f"{patient.fname} {patient.lname}'s date of birth is {dob}."


async def handle_get_phone(parsed, db, state, request, llm_runner, intent, user_id):

    patient, error = resolve_patient_with_confirmation(parsed, db, state, intent, user_id)
    if error:
        return error

    if not patient.patient_phone_number:
        return "No phone number recorded."

    phone = patient.patient_phone_number

    state.last_patient_id = patient.patient_id
    state.last_patient_name = f"{patient.fname} {patient.lname}"
    state.last_intent = "get_phone_for_patient"

    log_audit(db, log_type="chatbot", action="GET PHONE FOR PATIENT", extra={"patient_id": str(patient.patient_id), "phone": phone})

    return f"{patient.fname} {patient.lname}'s phone number is {phone}."


async def handle_get_email(parsed, db, state, request, llm_runner, intent, user_id):

    patient, error = resolve_patient_with_confirmation(parsed, db, state, intent, user_id)
    if error:
        return error

    if not patient.patient_email_address:
        return "No email address recorded."

    email = patient.patient_email_address

    state.last_patient_id = patient.patient_id
    state.last_patient_name = f"{patient.fname} {patient.lname}"
    state.last_intent = "get_email_for_patient"

    log_audit(db, log_type="chatbot", action="GET EMAIL FOR PATIENT", extra={"patient_id": str(patient.patient_id), "email": email})

    return f"{patient.fname} {patient.lname}'s email is {email}."


# =====================================================
# REPORT RELATED
# =====================================================

async def handle_get_patient_for_report(parsed, db, state, request, llm_runner, intent, user_id):

    report = resume_confirmed_entity(state, intent, "report", db, Report, user_id)

    if not report:
        report_reference = parsed.get("report_name")
        if not report_reference:
            return "Which report are you referring to?"

        result = resolve_report_by_name(report_reference, db, user_id)

        if not result.entities:
            return f"I couldn’t find a report matching '{report_reference}'."

        if result.requires_confirmation:
            report = result.entities[0]
            state.pending_confirmation = {
                "entity_type": "report",
                "entity_id": report.report_id,
                "intent": intent,
                "parsed": parsed,
            }
            return f"Did you mean {report.filename}?"

        if len(result.entities) > 1:
            names = "\n".join(f"- {r.filename}" for r in result.entities[:5])
            return (
                "I found multiple matching reports:\n"
                f"{names}\n"
                "Can you be more specific?"
            )

        report = result.entities[0]

    patient = db.get(Patient, report.patient_id)
    if not patient:
        return "The patient for that report could not be found."

    state.last_report_ids = [report.report_id]
    state.last_report_filenames = [report.filename]
    state.last_intent = "get_patient_for_report"

    log_audit(db, log_type="chatbot", action="FIND PATIENT FOR REPORT", extra={"patient_id": str(patient.patient_id), "report_id": str(report.report_id)})

    return f"The patient for that report is {patient.fname} {patient.lname}."


# unsure how Document Q&A works. unclear if its bugged or if its used differently.

# =====================================================
# DOCUMENT Q&A
# =====================================================

async def handle_ask_question_about_document(parsed, db, state, request, llm_runner, intent, user_id):

    question = parsed.get("question")
    report_reference = parsed.get("report_name")
    textinput_reference = parsed.get("textinput_name")

    reference = report_reference or textinput_reference
    if not reference:
        return "Which document would you like me to look at?"

    text_input = resume_confirmed_entity(state, intent, "textinput", db, Input, user_id)
    report = resume_confirmed_entity(state, intent, "report", db, Report, user_id)

    content = None
    document_name = None

    if not text_input and not report:
        text_result = resolve_textinput_by_name(reference, db, user_id)

        if text_result.requires_confirmation:
            text_input = text_result.entities[0]
            state.pending_confirmation = {
                "entity_type": "textinput",
                "entity_id": text_input.input_id,
                "intent": intent,
                "parsed": parsed,
            }
            return f"Did you mean {text_input.filename}?"

        if len(text_result.entities) == 1:
            text_input = text_result.entities[0]

    if text_input:
        content = text_input.content
        document_name = text_input.filename

    if not content:
        if not report:
            report_result = resolve_report_by_name(reference, db, user_id)

            if not report_result.entities:
                return "I couldn’t find that document."

            if report_result.requires_confirmation:
                report = report_result.entities[0]
                state.pending_confirmation = {
                    "entity_type": "report",
                    "entity_id": report.report_id,
                    "intent": intent,
                    "parsed": parsed,
                }
                return f"Did you mean {report.filename}?"

            if len(report_result.entities) > 1:
                names = "\n".join(f"- {r.filename}" for r in report_result.entities[:5])
                return (
                    "I found multiple matching documents:\n"
                    f"{names}\n"
                    "Can you be more specific?"
                )

            report = report_result.entities[0]

        content = fetch_report_markdown(report)
        document_name = report.filename

        print("REPORT:", report.filename)
        print("CONTENT TYPE:", type(content))
        print("CONTENT:", content)

        if not content:
            return "This document doesn’t have any readable text."
            
    if not document_name:
        return "I couldn’t find that document."

    prompt = f"""
You are a medical records assistant.

The document the user is referring to is named "{document_name}".
The title inside the document may be different from its filename. Treat them as the same document.

Answer ONLY using the document content below.
If the answer is not present, say so clearly.

Document name:
{document_name}

Document content:
{content}

Question:
{question}
""".strip()

    log_audit(db, log_type="chatbot", action="ASK QUESTION ABOUT DOCUMENT", extra={"question": question})
    state.last_intent = "ask_question_about_document"

    return await llm_runner(prompt, request)


# =====================================================
# OTHER
# =====================================================

async def handle_conversation(parsed, db, state, request, llm_runner, intent, user_id):

    question = parsed.get("question", "")

    prompt = f"""
You are a friendly, helpful chatbot named PsodoBot.

Respond naturally and briefly.

User message:
{question}
""".strip()

    log_audit(db, log_type="chatbot", action="CONVERSATION QUESTION", extra={"question": question})
    state.last_intent = "conversation"

    result = await llm_runner(prompt, request)

    return result["text"]

async def handle_domain_question(parsed, db, state, request, llm_runner, intent, user_id):

    return (
        "I can’t help diagnose patients or give medical advice. "
        "For clinical decisions, please consult a qualified healthcare professional.\n\n"
        "If you’d like, I can help you find patient reports, summaries, or contact details."
    )


# =====================================================
# CONFIRMATION RESUME HELPER
# =====================================================

def resume_confirmed_entity(state, intent, entity_type, db, model_class, user_id):
    if (
        state.confirmed_entity
        and state.confirmed_entity["intent"] == intent
        and state.confirmed_entity["entity_type"] == entity_type
    ):
        entity_id = state.confirmed_entity["entity_id"]

        # Get the primary key column dynamically
        mapper = inspect(model_class)
        pk_column = mapper.primary_key[0]

        entity = (
            db.query(model_class)
            .filter(
                pk_column == entity_id,
                model_class.owner_id == user_id
            )
            .first()
        )

        state.confirmed_entity = None
        return entity

    return None
