# app/services/get_user_by_id_service.py

from app.services.services_imports import *

def get_user_by_id(db: Session, user_id: UUID, endpoint: str, action: str, detail: str):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=NOT_FOUND, detail="User not found.")

    if action != "SYSTEM":
        log_audit(
            db,
            log_type="user",
            action=action,
            organisation_id=user.organisation_id,
            actor_user_id=user_id,
            detail=detail,
            endpoint=endpoint,
            item_id=user_id,
        )

    return user