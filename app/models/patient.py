# app/models/patient.py
from app.models.model_imports import *

class Patient(Base):
    __tablename__ = "patient"

    patient_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, nullable=False)

    fname = Column(String, nullable=False)

    lname = Column(String, nullable=False)

    dob = Column(Date, nullable=False)

    patient_phone_number = Column(String, unique=True)

    patient_email_address = Column(String, unique=True)

    diagnosis = Column(String)

    insurance = Column(String)

    employer_name = Column(String)

    employer_phone_number = Column(String)

    employer_company_name = Column(String)

    prior_occupation_to_incident = Column(String)

    owner_id = Column(UUID(as_uuid=True), ForeignKey("user.user_id"), nullable=False)

    owner = relationship("User", back_populates="patients")

    # Optional: you may want to define the reverse side for reports if used
    reports = relationship("Report", back_populates="patient")

    inputs = relationship("Input", back_populates="patient")