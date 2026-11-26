# app/routes/chatbot_routes.py
from app.routes.routes_imports import *
from app.services.admin_service import get_current_user_from_token

router = APIRouter(prefix="/chatbot", tags=["chatbot"])

@router.post("/", response_model=ChatResponse)
async def chat(response: Response, request: Request, req: ChatRequest, db: Session = Depends(get_db), token = Depends(get_token)):
    
    validate_token(request, token)

    user = get_current_user_from_token(response, token, db)
    
    state = await get_conversation_state(str(user.user_id))

    print(f"confirmed_entity: {state.confirmed_entity}")
    print(f"last_intent: {state.last_intent}")
    print(f"last_patient_id: {state.last_patient_id}")
    print(f"last_patient_name: {state.last_patient_name}")
    for filename in state.last_report_filenames:
        print(f"last_report_filename: {filename}")
    for report_id in state.last_report_ids:
        print(f"last_report_id: {report_id}")
    print(f"pending_confirmation {state.pending_confirmation}")

    try:
        answer = await answer_question(
            req.message,
            db,
            state,
            request,
            user.user_id
        )

        print(type(answer))
        print(answer)

        return ChatResponse(answer=answer)

    except asyncio.CancelledError:
        
        raise HTTPException(status_code=CLIENT_CLOSED_REQUEST, detail="Client closed request")
