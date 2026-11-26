# app/models/elevation_request.py
from app.models.model_imports import *


class ElevationRequest(Base):
    __tablename__ = "elevation_request"

    request_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    requestor_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    requested_scopes = Column(JSON, nullable=False)

    requested_duration_minutes = Column(Integer, nullable=False)

    requested_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    status = Column(String, default="pending")  # pending | approved | rejected | revoked

    approved_by_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=True)

    approved_at = Column(DateTime(timezone=True), nullable=True)

    requestor = relationship("User", foreign_keys=[requestor_id])
    approver = relationship("User", foreign_keys=[approved_by_id])
