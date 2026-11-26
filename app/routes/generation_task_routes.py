# app/routes/generation_task_routes.py
from app.routes.routes_imports import *
from app.models import GenerationTask
from app.schemas.generation_task import GenerationTaskResponse
from uuid import UUID
from app.services.admin_service import get_current_user_from_token

router = APIRouter(prefix="/generation-task", tags=["generation-task"])


@router.get("/{task_id}", response_model=GenerationTaskResponse)
def get_generation_task(
    task_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token = Depends(get_token)
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    # Get task and verify user owns it
    task = db.query(GenerationTask).filter(
        GenerationTask.id == task_id,
        GenerationTask.user_id == user.user_id
    ).first()

    if not task:
        raise HTTPException(status_code=404, detail="Task not found or permission denied")

    return GenerationTaskResponse(
        generation_task_complete=task.generation_task_complete,
        report_id=task.report_id,
        error=task.error
    )
