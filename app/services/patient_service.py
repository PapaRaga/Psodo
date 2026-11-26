# app/services/patient_service.py
from app.services.services_imports import *
from app.services.audit_service import log_audit
def create_patient(db: Session, patient_data: PatientCreate, endpoint: str, action: str, detail: str) -> Patient:
    # Ensure the owner exists
    owner = db.query(User).filter(User.user_id == patient_data.owner_id).first()
    if not owner:
        raise HTTPException(status_code=NOT_FOUND, detail="Owner (user) not found.")

    new_patient = Patient(
        fname=patient_data.fname,
        lname=patient_data.lname,
        dob=patient_data.dob,
        patient_phone_number=patient_data.patient_phone_number,
        patient_email_address=patient_data.patient_email_address,
        diagnosis=patient_data.diagnosis,
        insurance=patient_data.insurance,
        employer_name=patient_data.employer_name,
        employer_phone_number=patient_data.employer_phone_number,
        employer_company_name=patient_data.employer_company_name,
        prior_occupation_to_incident=patient_data.prior_occupation_to_incident,
        owner_id=patient_data.owner_id
    )
    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)

    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=owner.user_id,
        actor_name=f"{owner.fname} {owner.lname}",
        item_id=new_patient.patient_id,
        item_name=f"{new_patient.fname} {new_patient.lname}",
    )

    return new_patient

def get_patient_by_id(db: Session, patient_id: UUID, user: User, endpoint: str, action: str, detail: str) -> Patient:
    
    patient = (
        db.query(Patient)
        .filter(Patient.patient_id == patient_id)
        .filter(Patient.owner_id == user.user_id)
        .first()
    )
    #patient = db.query(Patient).filter(Patient.patient_id == patient_id).first()
    
    if not patient:
        raise HTTPException(status_code=NOT_FOUND, detail="Patient not found.")


    log_audit(
        db,
        log_type="user",
        action=action,
        detail=detail,
        endpoint=endpoint,
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=patient.patient_id,
        item_name=f"{patient.fname} {patient.lname}",
    )
    return patient