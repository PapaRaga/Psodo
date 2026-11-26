# app/services/audit_service.py
from app.models.audit_log import AuditLog
from app.services.services_imports import *


def log_audit(
    db: Session,
    log_type: str,
    action: str,
    organisation_id: UUID = None,
    actor_user_id: UUID = None,
    actor_name: str = None,
    detail: str = None,
    endpoint: str = None,
    item_id: UUID = None,
    item_name: str = None,
    extra: dict = None,
):
    """
    Unified audit logger for all log types.

    log_type: "admin" | "user" | "chatbot" | "system"
    action:   e.g. "LOGIN", "POST", "ELEVATION_REQUEST"
    detail:   e.g. "CREATED_PATIENT", "ACCESSED_REPORT"
    """
    log = AuditLog(
        log_type=log_type,
        organisation_id=organisation_id,
        actor_user_id=actor_user_id,
        actor_name=actor_name,
        action=action,
        detail=detail,
        endpoint=endpoint,
        item_id=item_id,
        item_name=item_name,
        extra=extra,
    )
    db.add(log)
    db.commit()
