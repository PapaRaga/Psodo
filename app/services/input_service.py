# app/services/input_service.py
from app.services.services_imports import *
from app.services.audit_service import log_audit
from app.services.user_service import get_user_by_id
from io import BytesIO
from app.services.file_sanity_service import check_file_sanity
from pypdf import PdfReader
import docx


def create_input(db: Session, input_data: InputCreate, endpoint: str, action: str, detail: str, user_id: UUID):
    new_input = Input(**input_data.model_dump())
    db.add(new_input)
    db.commit()
    db.refresh(new_input)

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
        item_id=new_input.input_id,
        item_name=new_input.filename,
    )

    return new_input


def get_input_by_id(db: Session, input_id: UUID, endpoint: str, action: str, detail: str, user_id: UUID):
    input_obj = (
        db.query(Input)
        .filter(Input.input_id == input_id, Input.owner_id == user_id)
        .first()
    )

    if not input_obj:
        raise HTTPException(status_code=NOT_FOUND, detail="Input not found")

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
        item_id=input_id,
        item_name=input_obj.filename,
    )

    return input_obj

def create_input_from_bytes(db, *, user, owner_id: UUID, filename: str, raw_bytes: bytes, filepath: str, patient_id: Optional[UUID] = None, source_input_id: Optional[UUID] = None):

    ext = filename.split(".")[-1].lower()

    if ext not in ["txt", "pdf", "docx", "md"]:
        raise HTTPException(
            BAD_REQUEST,
            "Only .txt, .pdf, .docx, .md are supported.",
        )
    
    file_buffer = BytesIO(raw_bytes)
    check_file_sanity(file_buffer, filename)

    content = None
    file_buffer.seek(0)

    if ext in ["txt", "md"]:
        content = file_buffer.read().decode("utf-8")

    elif ext == "pdf":
        reader = PdfReader(file_buffer)
        content = "\n".join(
            page.extract_text() or ""
            for page in reader.pages
        )

    elif ext == "docx":
        doc = docx.Document(file_buffer)
        content = "\n".join(
            p.text
            for p in doc.paragraphs
        )

    if not content or not content.strip():
        raise HTTPException(
            BAD_REQUEST,
            "No extractable text found in file.",
        )
    
    input_data = InputCreate(
        owner_id=owner_id,
        input_type="text",
        filename=filename,
        filepath=filepath,
        content=content,
        patient_id=patient_id,
        source_input_id=source_input_id,
    )

    return create_input(
        db,
        input_data,
        "/inputs/text",
        "CREATE",
        "CREATED_TEXT_INPUT",
        owner_id,
    )

