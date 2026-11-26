# app/models/custom_report_format.py
from app.models.model_imports import *

class CustomReportFormat(Base):

    __tablename__ = "custom_report_format"

    custom_format_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )

    organisation_id = Column(
        UUID(as_uuid=True),
        ForeignKey("organisation.organisation_id"),
        nullable=True
    )

    user_group_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user_group.user_group_id"),
        nullable=True
    )

    title = Column(String, nullable=False)
    template = Column(String, nullable=False)
    description = Column(String, nullable=False)
    cover_page_info = Column(String, nullable=False)
    sections = Column(String, nullable=False)
    empty_payload = Column(String, nullable=False)
    default = Column(Boolean, nullable=False, default=False)

    createdby_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user.user_id"),
        nullable=False
    )

    # Relationships
    organisation = relationship(
        "Organisation",
        back_populates="custom_report_formats"
    )

    user_group = relationship(
        "UserGroup",
        back_populates="custom_report_formats"
    )

    creator = relationship(
        "User",
        back_populates="custom_report_formats"
    )

    reports = relationship(
        "Report",
        back_populates="custom_report_format",
        cascade="all, delete-orphan"
    )
