# app/services/chatbot/chatbot_service.py
from app.services.services_imports import *
from app.services.chatbot.resolvers import *
from app.services.chatbot.intent_router import route_intent, detect_confirmation
from app.services.chatbot.state import ConversationState, resolve_followup_intent
# this file will contain API layer calls and does zero business logic processing.
# responsibilities include:
# - recieve (question, db, state, request) from API layer
# - check if theres a pending clarification
# - call intent extractor
# - pass result to router
# - return final string response
# coordinates everything, but does not know how anything works

async def answer_question(
    question: str,
    db: Session,
    state: ConversationState,
    request: Request,
    user_id: UUID
) -> str:

    # 1 Confirmation handling
    confirmation_response = await handle_confirmation(
        question=question,
        db=db,
        state=state,
        request=request,
        llm_runner=run_llm_with_disconnect,
        user_id=user_id
    )
    if confirmation_response:
        return confirmation_response

    try:
        # 2 Intent extraction
        parsed = await extract_intent(question, request)

        # Inject original user question
        parsed["question"] = question

        # 3 Resolve follow-up intent
        raw_intent = parsed.get("intent")
        intent = resolve_followup_intent(raw_intent, state=state)

        if intent not in ALLOWED_INTENTS:
            return "Unsupported request."

        # 4 Route intent
        return await route_intent(
            intent=intent,
            parsed=parsed,
            db=db,
            state=state,
            request=request,
            llm_runner=run_llm_with_disconnect,
            user_id=user_id
        )

    except asyncio.CancelledError:
        raise

        
    

async def run_llm_with_disconnect(
        prompt: str,
        request: Request,
) -> str:
    llm_task = asyncio.create_task(prompt_llm(prompt))
    watcher_task = asyncio.create_task(disconnect_watcher(request))

    done, pending = await asyncio.wait(
        {llm_task, watcher_task},
        return_when=asyncio.FIRST_COMPLETED
    )

    for task in pending:
        task.cancel()

    if watcher_task in done:
        print("cancelling LLM task") # TO BE REMOVED AFTER CHATBOT IS DONE
        raise asyncio.CancelledError()

    return llm_task.result()

async def disconnect_watcher(request: Request):
    while True:
        if await request.is_disconnected():
            raise asyncio.CancelledError()
        await asyncio.sleep(0.1)


async def handle_confirmation(
    question: str,
    db: Session,
    state: ConversationState,
    request: Request,
     llm_runner,
     user_id: UUID
) -> str | None:

    confirmation = detect_confirmation(question)

    if not state.pending_confirmation or not confirmation:
        return None

    pending = state.pending_confirmation
    state.pending_confirmation = None

    if confirmation == "yes":
        return await confirm_entity(pending, db, state, request, llm_runner, user_id)
    if confirmation == "no":
        return "Okay, could you clarify the name?"

    return None


async def confirm_entity(
    pending: dict,
    db: Session,
    state: ConversationState,
    request: Request,
    llm_runner,
    user_id: UUID
) -> str:

    entity_type = pending["entity_type"]
    entity_id = pending["entity_id"]
    intent = pending["intent"]
    parsed = pending["parsed"]

    if entity_type == "patient":
        patient = db.get(Patient, entity_id)
        if not patient:
            return "That patient could not be found."

        # update state
        state.last_patient_id = patient.patient_id
        state.last_patient_name = f"{patient.fname} {patient.lname}"

        # inject into parsed so handler has correct ID
        parsed["patient_id"] = patient.patient_id

        # mark as confirmed so handlers can resume without re-prompting
        state.confirmed_entity = {
            "intent": intent,
            "entity_type": "patient",
            "entity_id": patient.patient_id,
        }

        # resume original intent
        return await route_intent(
            intent=intent,
            parsed=parsed,
            db=db,
            state=state,
            request=request,
            llm_runner=llm_runner,
            user_id=user_id
        )
    
    if entity_type == "report":
        report = db.get(Report, entity_id)
        if not report:
            return "That report could not be found."

        parsed["report_id"] = report.report_id

        # mark as confirmed so handlers can resume without re-prompting
        state.confirmed_entity = {
            "intent": intent,
            "entity_type": "report",
            "entity_id": report.report_id,
        }

        return await route_intent(
            intent=intent,
            parsed=parsed,
            db=db,
            state=state,
            request=request,
            llm_runner=llm_runner,
        )
    

    if entity_type == "textinput":
        text_input = db.get(Input, entity_id)
        if not text_input:
            return "That document could not be found."

        parsed["textinput_id"] = text_input.input_id

        # mark as confirmed so handlers can resume without re-prompting
        state.confirmed_entity = {
            "intent": intent,
            "entity_type": "textinput",
            "entity_id": text_input.input_id,
        }

        return await route_intent(
            intent=intent,
            parsed=parsed,
            db=db,
            state=state,
            request=request,
            llm_runner=llm_runner,
        )



    return "Unsupported entity type."



async def extract_intent(
    question: str,
    request: Request,
) -> dict:
    prompt = build_intent_prompt(question)
    raw = await run_llm_with_disconnect(prompt, request)
    print(f"[extract_intent] Raw LLM output: {raw!r}")

    try:
        # Unwrap Ollama response envelope
        if isinstance(raw, dict):
            raw = raw.get("text", "")

        # Strip markdown fences if model ignores formatting instructions
        cleaned = raw.strip()
        if cleaned.startswith("```"):
            cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
            cleaned = re.sub(r"\s*```$", "", cleaned)
            cleaned = cleaned.strip()

        parsed = json.loads(cleaned)
        print("PARSED LLM OUTPUT:", parsed)
        return parsed

    except (json.JSONDecodeError, AttributeError) as e:
        print(f"[extract_intent] Failed to parse LLM output: {e!r}\nRaw: {raw!r}")
        return {}
