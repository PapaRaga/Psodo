# app/models/generation_status.py
from app.models.model_imports import *

class GenerationStatus(Base):

    __tablename__ = "generation-status"

    generationstatus_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)

    owner_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False, unique=True)

    progress_numerator = Column(Integer, default=0)
    progress_denominator = Column(Integer, default=100)

    owner = relationship("User", back_populates="generation_status")