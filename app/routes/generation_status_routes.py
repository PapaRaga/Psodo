# app/routes/generation_status_routes.py
from app.routes.routes_imports import *

router = APIRouter(prefix="/generation-status", tags=["generation-status"])

@router.get("/", response_model=GenerationStatusResponse)
def get_generation_status_route(response: Response, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    return get_generation_status_by_user_id(db, user.user_id)