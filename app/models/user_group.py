# app/models/user_group.py
from app.models.model_imports import *


class UserGroup(Base):
    __tablename__ = "user_group"

    user_group_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    name = Column(String, unique=True, nullable=False)
    description = Column(String, nullable=True)

    organisation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organisation.organisation_id"),
        nullable=False
    )

    custom_report_formats = relationship(
        "CustomReportFormat",
        back_populates="user_group",
        cascade="all"
    )

    organisation = relationship("Organisation", back_populates="user_groups")

    # ONE UserGroup -> MANY Users
    users = relationship(
        "User",
        back_populates="user_group",
        cascade="all"
    )