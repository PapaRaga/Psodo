# app/models/generation_task.py
from app.models.model_imports import *

class GenerationTask(Base):

    __tablename__ = "generation_task"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)

    user_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    generation_task_complete = Column(Boolean, default=False, nullable=False)

    report_id = Column(UUID(as_uuid=True), ForeignKey("report.report_id"), nullable=True)

    error = Column(String, nullable=True)

    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    # ---------- Relationships ----------

    user = relationship("User", back_populates="generation_tasks")

    report = relationship("Report", foreign_keys=[report_id])
