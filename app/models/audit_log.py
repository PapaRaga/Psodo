# app/models/audit_log.py
from app.models.model_imports import *


class AuditLog(Base):
    __tablename__ = "audit_log"

    audit_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    organisation_id = Column(UUID(as_uuid=True), ForeignKey("organisation.organisation_id"), nullable=True)

    log_type = Column(String, nullable=False)  # "admin" | "user" | "chatbot" | "system"

    actor_user_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=True)

    actor_name = Column(String, nullable=True)  # denormalised name snapshot at time of action

    action = Column(String, nullable=False)  # e.g. LOGIN, POST, GET, ELEVATION_REQUEST

    detail = Column(String, nullable=True)  # e.g. CREATED_PATIENT, ACCESSED_REPORT

    endpoint = Column(String, nullable=True)

    item_id = Column(UUID(as_uuid=True), nullable=True)

    item_name = Column(String, nullable=True)

    extra = Column(JSON, nullable=True)

    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    organisation = relationship("Organisation")
    actor = relationship("User")
