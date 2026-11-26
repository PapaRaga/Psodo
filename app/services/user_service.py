# app/services/user_service.py
from sqlalchemy import exists
from app.models.user_group import UserGroup
from app.services.services_imports import *
from app.services.generation_status_service import create_generation_status
from app.services.audit_service import log_audit


def create_user(db: Session, user_data: UserCreate, organisation_id: UUID):
    existing_user = db.query(User).filter(
        or_(User.email == user_data.email, User.username == user_data.username)
    ).first()

    if existing_user:
        raise HTTPException(status_code=BAD_REQUEST, detail="Email or username already in use.")

    salt = bcrypt.gensalt()
    hashed_password = bcrypt.hashpw(user_data.password.encode("utf-8"), salt)

    new_user = User(
        fname=user_data.fname,
        lname=user_data.lname,
        username=user_data.username,
        email=user_data.email,
        password=hashed_password.decode("utf-8"),
        organisation_id=organisation_id,
        user_group_id=user_data.user_group_id if user_data.user_group_id else None,
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    gen_status_data = CreateGenerationStatus(owner_id=new_user.user_id)
    create_generation_status(db, gen_status_data)

    return new_user


def get_reports_by_user_id(db: Session, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return db.query(Report).filter(Report.user_id == user_id).all()


def get_custom_report_formats_by_user_id(db: Session, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    filters = [CustomReportFormat.createdby_id == user_id]
    if user.user_group_id:
        filters.append(CustomReportFormat.user_group.any(UserGroup.user_group_id == user.user_group_id))
    else:
        filters.append(CustomReportFormat.organisation_id == user.organisation_id)

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return db.query(CustomReportFormat).filter(or_(*filters)).all()


def get_patients_by_user_id(db: Session, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return db.query(Patient).filter(Patient.owner_id == user_id).all()


def get_inputs_by_user_id(db: Session, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return db.query(Input).filter(Input.owner_id == user_id).all()



def get_user_by_username(db: Session, username: str, endpoint: str, action: str, detail: str):
    user = db.query(User).filter(User.username == username).first()
    if not user:
        raise HTTPException(status_code=NOT_FOUND, detail="User not found.")

    if action != "SYSTEM":
        log_audit(
            db,
            log_type="user",
            action=action,
            organisation_id=user.organisation_id,
            actor_user_id=user.user_id,
            detail=detail,
            endpoint=endpoint,
            item_id=user.user_id,
        )

    return user


def modify_custom_report_format(db: Session, user_id: UUID, format_id: UUID, custom_report_format_data: CustomReportFormatUpdate, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    format = (
        db.query(CustomReportFormat)
        .filter(CustomReportFormat.custom_format_id == format_id, CustomReportFormat.createdby_id == user_id)
        .first()
    )

    if not format:
        raise HTTPException(status_code=NOT_FOUND, detail="Custom report format not found.")

    if format.organisation_id or format.user_group_id:
        raise HTTPException(status_code=FORBIDDEN, detail="Only user-owned custom report formats can be modified.")

    new_data = custom_report_format_data.model_dump(exclude_unset=True, exclude_none=True)
    for key, value in new_data.items():
        setattr(format, key, value)

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
        item_id=format_id,
        item_name=format.title,
    )

    db.commit()
    db.refresh(format)
    return format


def modify_patient(db: Session, patient_id: UUID, patient_data: PatientUpdate, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    patient = (
        db.query(Patient)
        .filter(Patient.patient_id == patient_id, Patient.owner_id == user_id)
        .first()
    )

    if not patient:
        raise HTTPException(status_code=NOT_FOUND, detail="Patient not found.")

    new_data = patient_data.model_dump(exclude_unset=True, exclude_none=True)
    new_data.pop("patient_id", None)

    for key, value in new_data.items():
        setattr(patient, key, value)

    try:
        db.commit()
    except IntegrityError as e:
        db.rollback()
        error_msg = str(e.orig).lower()
        if "patient_email_address" in error_msg:
            raise HTTPException(status_code=CONFLICT, detail="Email already exists")
        if "patient_phone_number" in error_msg:
            raise HTTPException(status_code=CONFLICT, detail="Phone number already exists")
        raise HTTPException(status_code=NOT_FOUND, detail="Duplicate value")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
        item_id=patient_id,
        item_name=f"{patient.fname} {patient.lname}",
    )

    db.refresh(patient)
    return patient


def search_patient(db: Session, search_words: str, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    terms = search_words.strip().lower().split()
    query = db.query(Patient).filter(Patient.owner_id == user_id)
    for word in terms:
        pattern = f"%{word}%"
        query = query.filter(
            or_(func.lower(Patient.fname).like(pattern), func.lower(Patient.lname).like(pattern))
        )

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return query.all()


def delete_patient(db: Session, patient_id: UUID, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    patient = (
        db.query(Patient)
        .filter(Patient.patient_id == patient_id, Patient.owner_id == user_id)
        .first()
    )

    if not patient:
        raise HTTPException(status_code=NOT_FOUND, detail="Patient not found.")

    has_reports = db.query(exists().where(Report.patient_id == patient_id)).scalar()
    if has_reports:
        raise HTTPException(status_code=CONFLICT, detail="Patient cannot be deleted because reports exist.")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
        item_id=patient_id,
        item_name=f"{patient.fname} {patient.lname}",
    )

    db.delete(patient)
    db.commit()


def delete_custom_report_format(db: Session, format_id: UUID, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    format = (
        db.query(CustomReportFormat)
        .filter(CustomReportFormat.custom_format_id == format_id, CustomReportFormat.createdby_id == user_id)
        .first()
    )

    if not format:
        raise HTTPException(status_code=NOT_FOUND, detail="Custom report format not found.")

    if format.createdby_id != user_id:
        raise HTTPException(status_code=FORBIDDEN, detail="You can only delete your own custom report formats.")

    if format.organisation_id or format.user_group_id:
        raise HTTPException(status_code=FORBIDDEN, detail="Only user-owned custom report formats can be deleted.")

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
        item_id=format_id,
        item_name=format.title,
    )

    db.delete(format)
    db.commit()


def search_report(db: Session, search_words: str, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    terms = search_words.strip().lower().split()
    query = db.query(Report).filter(Report.user_id == user_id)
    for word in terms:
        pattern = f"%{word}%"
        query = query.filter(func.lower(Report.filename).like(pattern))

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return query.all()


def search_report_format(db: Session, search_words: str, user_id: UUID, endpoint: str, action: str, detail: str):
    user = db.query(User).filter(User.user_id == user_id).one()

    words = search_words.strip().lower().split()

    ownership_filter = [CustomReportFormat.createdby_id == user.user_id]
    if user.user_group_id:
        ownership_filter.append(CustomReportFormat.user_group_id == user.user_group_id)
    else:
        ownership_filter.append(CustomReportFormat.organisation_id == user.organisation_id)

    query = db.query(CustomReportFormat).filter(or_(*ownership_filter))
    for word in words:
        pattern = f"%{word}%"
        query = query.filter(func.lower(CustomReportFormat.title).like(pattern))

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return query.all()


def search_notes(db: Session, search_words: str, user_id: UUID, endpoint: str, action: str, detail: str):
    user = get_user_by_id(db, user_id, "SYSTEM", "SYSTEM", "SYSTEM")

    terms = search_words.strip().lower().split()
    query = db.query(Input).filter(Input.owner_id == user_id, Input.input_type == "text")
    for word in terms:
        pattern = f"%{word}%"
        query = query.filter(func.lower(Input.filename).like(pattern))

    log_audit(
        db,
        log_type="user",
        action=action,
        organisation_id=user.organisation_id,
        actor_user_id=user_id,
        actor_name=f"{user.fname} {user.lname}",
        detail=detail,
        endpoint=endpoint,
    )

    return query.all()
