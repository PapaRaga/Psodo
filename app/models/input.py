# app/models/input.py
from app.models.model_imports import *


class Input(Base):

    __tablename__ = "input"

    input_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)

    input_type = Column(String, nullable=False)  # "text" or "audio"

    filename = Column(String, nullable=False)

    filepath = Column(String, nullable=False)

    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Text-only fields
    content = Column(String, nullable=True)

    # Audio-only fields
    duration = Column(Float, nullable=True)   # seconds
    filetype = Column(String, nullable=True)  # "mp3" or "m4a"

    owner_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    patient_id = Column(UUID(as_uuid=True), ForeignKey("patient.patient_id"), nullable=True)

    # Self-referential: a text input that is a transcript of an audio input
    source_input_id = Column(UUID(as_uuid=True), ForeignKey("input.input_id"), nullable=True)

    owner = relationship("User", back_populates="inputs")

    patient = relationship("Patient", back_populates="inputs")

    source_input = relationship("Input", remote_side="Input.input_id", foreign_keys=[source_input_id])

    reports = relationship(
        "Report",
        secondary="report_input_association",
        back_populates="inputs"
    )
