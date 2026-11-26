# app/models/user.py
from app.models.model_imports import *

class User(Base):

    __tablename__ = "user"

    user_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)

    username = Column(String, unique=True, nullable=False)
    
    email = Column(String, unique=True, nullable=False)

    fname = Column(String, nullable=False)

    lname = Column(String, nullable=False)

    password = Column(String, nullable=False)

    organisation_id = Column(UUID(as_uuid=True), ForeignKey("organisation.organisation_id"), nullable=False)

    user_group_id = Column(UUID(as_uuid=True), ForeignKey("user_group.user_group_id"), nullable=True)

    role = Column(String, nullable=False, default="user")  # "super_admin" | "org_admin" | "org_owner" | "user"

    active = Column(Boolean, default=True, nullable=False)

    organisation = relationship("Organisation", back_populates="users")

    patients = relationship("Patient", back_populates="owner", cascade="all, delete-orphan")

    reports = relationship("Report", back_populates="user", cascade="all, delete-orphan")

    inputs = relationship("Input", back_populates="owner", cascade="all, delete-orphan")

    generation_status = relationship("GenerationStatus", uselist=False, back_populates="owner")

    generation_tasks = relationship("GenerationTask", back_populates="user", cascade="all, delete-orphan")

    custom_report_formats = relationship(
        "CustomReportFormat",
        back_populates="creator",
        cascade="all, delete-orphan"
    )

    user_group = relationship("UserGroup", back_populates="users")