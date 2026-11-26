# app/models/admin_elevation.py
from app.models.model_imports import *


class AdminElevation(Base):
    __tablename__ = "admin_elevation"

    elevation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    user_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    approved_by_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    scopes = Column(JSON, nullable=False)

    expires_at = Column(DateTime(timezone=True), nullable=False)

    active = Column(Boolean, default=True)

    elevated_user = relationship("User", foreign_keys=[user_id])
    approver = relationship("User", foreign_keys=[approved_by_id])
