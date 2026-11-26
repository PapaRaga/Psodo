# app/services/intent_prompt_service.py

from app.services.intents import ALLOWED_INTENTS

def build_intent_prompt(question: str) -> str:
    
    allowed = "\n".join(f"- {i}" for i in ALLOWED_INTENTS)

    return f"""
You are an information extraction system.

Return ONLY valid JSON.
No markdown.
No explanations.

- Use intent "conversation" for greetings, small talk, thanks, or casual messages that do NOT request data or actions.

- Use intent "domain_question" when the user asks for general medical,
  clinical, or health-related advice or explanations that are NOT
  about retrieving data from the system.

- If the question does not clearly match any intent, use intent "unknown".

- A REPORT refers to files such as medical reports, scans, PDFs,
  documents, or filenames stored as Report entities.

Intent rules:
- If the question asks to list or count reports for a PERSON'S NAME, assume the name refers to a PATIENT.
- The word "patient" does NOT need to be explicitly mentioned.
- Use "get_patient_for_report" ONLY when the question refers to a REPORT (file, document, report name).
- Use "ask_question_about_document" when the user asks to summarize, explain,
  or ask questions about notes, reports, documents, files, or assessments.
- Use "count_reports_for_patient" ONLY when the user asks "how many", "count",
  or otherwise requests a number.
- Use "list_reports_for_patient" ONLY when the user asks to see, list, show,
  or enumerate reports belonging to a person.

Allowed intents:
{allowed}

JSON schema:
{{
  "intent": string,
  "patient_name": string | null,
  "report_name": string | null,
  "textinput_name": string | null
}}

User question:
"{question}"
""".strip()
