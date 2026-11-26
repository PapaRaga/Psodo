# app/models/organisation.py
from app.models.model_imports import *

class Organisation(Base):

    __tablename__ = "organisation"

    organisation_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)
    organisation_name = Column(String, unique=True, nullable=False)
    max_users = Column(Integer, nullable=False, default=10)
    grace_percent = Column(Integer, nullable=False, default=0)

    admin_enabled = Column(Boolean, default=True, nullable=False)
    admin_disabled_until = Column(DateTime, nullable=True)

    users = relationship("User", cascade="all, delete-orphan")

    custom_report_formats = relationship(
        "CustomReportFormat",
        back_populates="organisation",
        cascade="all, delete-orphan"
    )

    user_groups = relationship(
        "UserGroup",
        back_populates="organisation", cascade="all, delete-orphan")
