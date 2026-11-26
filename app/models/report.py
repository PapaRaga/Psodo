# app/models/report.py
from app.models.model_imports import *

# Single association table linking reports to all inputs (text or audio)
report_input_association = Table(
    "report_input_association",
    Base.metadata,
    Column("report_id", UUID(as_uuid=True), ForeignKey("report.report_id")),
    Column("input_id", UUID(as_uuid=True), ForeignKey("input.input_id")),
)


class Report(Base):

    __tablename__ = "report"

    report_id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )

    custom_reportformat_id = Column(
        UUID(as_uuid=True),
        ForeignKey("custom_report_format.custom_format_id"),
        nullable=False
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("user.user_id"),
        nullable=False
    )

    patient_id = Column(
        UUID(as_uuid=True),
        ForeignKey("patient.patient_id"),
        nullable=False
    )

    pdf_filepath = Column(String)
    markdown_filepath = Column(String)
    docx_filepath = Column(String)
    filename = Column(String)

    # ---------- Relationships ----------

    custom_report_format = relationship(
        "CustomReportFormat",
        back_populates="reports",
        foreign_keys=[custom_reportformat_id]
    )

    user = relationship(
        "User",
        back_populates="reports",
        foreign_keys=[user_id]
    )

    patient = relationship(
        "Patient",
        back_populates="reports",
        foreign_keys=[patient_id]
    )

    inputs = relationship(
        "Input",
        secondary="report_input_association",
        back_populates="reports"
    )
