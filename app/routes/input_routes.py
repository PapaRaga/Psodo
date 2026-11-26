# app/routes/input_routes.py
from app.routes.routes_imports import *
from app.models.input import Input
from app.services.input_service import create_input, get_input_by_id
from typing import Optional
import io
import docx
from pypdf import PdfReader
from app.services.file_sanity_service import check_file_sanity
from app.services.input_service import create_input_from_bytes
from app.storage.aws_storage_provider import AWSStorageProvider

router = APIRouter(prefix="/inputs", tags=["inputs"])

# ──────────────────────────────────────────────
# TEXT INPUTS
# ──────────────────────────────────────────────

@router.post("/text", response_model=InputResponse, status_code=CREATED)
def create_textinput_route(
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
    file: UploadFile = File(...),
    user_id: UUID = Form(...),
    filename: str = Form(...),
    patient_id: Optional[UUID] = Form(None),
    source_input_id: Optional[UUID] = Form(None),
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    ext = filename.split(".")[-1].lower()
    if ext not in ["txt", "pdf", "docx", "md"]:
        raise HTTPException(BAD_REQUEST, "Only .txt, .pdf, .docx, .md are supported.")

    file_type_map = {"txt": "txt", "pdf": "pdf", "docx": "docx", "md": "markdown"}
    file_type = file_type_map[ext]

    raw_bytes = file.file.read()

    check_file_sanity(io.BytesIO(raw_bytes), filename)

    storage: StorageProvider = get_storage()

    object_path = storage.upload_file(
        org_id=user.organisation_id,
        user_id=user_id,
        file_type=file_type,
        filename=filename,
        category="textinput",
        file_buffer=io.BytesIO(raw_bytes),
    )

    file_bytes = io.BytesIO(raw_bytes)

    return create_input_from_bytes(
        db=db,
        user=user,
        owner_id=user_id,
        filename=filename,
        raw_bytes=raw_bytes,
        filepath=object_path,
        patient_id=patient_id,
        source_input_id=source_input_id,
    )

@router.post("/import")
def import_input_route(
    data: ImportInput,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token)
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    storage = AWSStorageProvider()

    existing = (
        db.query(Input)
        .filter(Input.filepath == f"{data.bucket}/{data.key}")
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail="This file has already been imported.",
    )

    raw_bytes = storage.download_file(
        bucket=data.bucket,
        key=data.key,
    )

    filename = data.key.split("/")[-1]

    return create_input_from_bytes(
        db=db,
        user=user,
        owner_id=user.user_id,
        filename=filename,
        raw_bytes=raw_bytes,
        filepath=f"{data.bucket}/{data.key}",
        patient_id=None,
        source_input_id=None,
    )

@router.get("/text/{input_id}", response_model=InputResponse)
def get_textinput_route(
    input_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)
    return get_input_by_id(db, input_id, "/inputs/text/{input_id}", "GET", "ACCESSED_TEXT_INPUT", user.user_id)


@router.get("/text/{input_id}/file/{file_type}")
def get_textinput_file_route(
    input_id: UUID,
    file_type: str,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)

    if file_type not in ["pdf", "markdown", "docx", "txt"]:
        raise HTTPException(BAD_REQUEST, "Invalid file type requested.")

    user = get_current_user_from_token(response, token, db)

    storage: StorageProvider = get_storage()

    text_input = (
        db.query(Input)
        .filter(Input.input_id == input_id, Input.owner_id == user.user_id, Input.input_type == "text")
        .first()
    )
    if not text_input:
        raise HTTPException(NOT_FOUND, "Text input not found.")

    try:
        file_stream = storage.retrieve_file(text_input.filepath)
    except Exception as e:
        raise HTTPException(INTERNAL_SERVER_ERROR, str(e))

    content_type, _ = mimetypes.guess_type(text_input.filepath)
    filename = text_input.filepath.split("/")[-1]

    log_audit(
        db,
        log_type="user",
        action="DOWNLOADED_TEXT_INPUT_FILE",
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=input_id,
        item_name=text_input.filename,
        endpoint=f"/inputs/text/{input_id}/file/{file_type}",
    )

    return StreamingResponse(
        file_stream,
        media_type=content_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.put("/text/{input_id}/rename", response_model=InputResponse, status_code=OK)
def rename_textinput_file(
    input_id: UUID,
    new_filename: str,
    file_type: str,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    text_input = (
        db.query(Input)
        .filter(Input.input_id == input_id, Input.owner_id == user.user_id, Input.input_type == "text")
        .first()
    )
    if not text_input:
        raise HTTPException(NOT_FOUND, "Text input not found.")
    
    storage: StorageProvider = get_storage()

    new_path = storage.rename_file(
        old_filepath=text_input.filepath,
        new_filename=new_filename,
        file_type=file_type,
        org_id=user.organisation_id,
        user_id=text_input.owner_id,
        category="textinput",
    )

    #new_path = rename_file_in_minio(
    #    old_filepath=text_input.filepath,
    #    new_filename=new_filename,
    #    file_type=file_type,
    #    user_id=text_input.owner_id,
    #    category="textinput",
    #    db=db,
    #)

    text_input.filename = new_filename
    text_input.filepath = new_path
    db.commit()
    db.refresh(text_input)

    log_audit(
        db,
        log_type="user",
        action="RENAMED_TEXT_INPUT_FILE",
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=input_id,
        item_name=new_filename,
        endpoint=f"/inputs/text/{input_id}/rename",
    )

    return text_input


# ──────────────────────────────────────────────
# AUDIO INPUTS
# ──────────────────────────────────────────────

@router.post("/audio", response_model=InputResponse, status_code=CREATED)
def create_audioinput_route(
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
    file: UploadFile = File(...),
    user_id: UUID = Form(...),
    filename: str = Form(...),
    duration: float = Form(...),
    filetype: str = Form(...),
):
    validate_token(response, token)

    user = get_current_user_from_token(response, token, db)

    if filetype not in ["mp3", "m4a"]:
        raise HTTPException(BAD_REQUEST, "Only .mp3 and .m4a files are supported.")

    if duration <= 0 or duration > 2 * 60 * 60:
        raise HTTPException(BAD_REQUEST, "Invalid audio duration. Must be less than 2 hours.")

    raw_bytes = file.file.read()

    storage: StorageProvider = get_storage()

    object_path = storage.upload_file(
        org_id=user.organisation_id,
        user_id=user_id,
        file_type=filetype,
        filename=filename,
        category="audioinput",
        file_buffer=io.BytesIO(raw_bytes),
    )

    input_data = InputCreate(
        owner_id=user_id,
        input_type="audio",
        filename=filename,
        filepath=object_path,
        duration=duration,
        filetype=filetype,
    )

    return create_input(
        db, input_data, "/inputs/audio", "CREATE", "CREATED_AUDIO_INPUT", user_id
    )

@router.get("/audio/{input_id}", response_model=InputResponse)
def get_audioinput_route(
    input_id: UUID,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)
    return get_input_by_id(db, input_id, f"/inputs/audio/{input_id}", "GET", "ACCESSED_AUDIO_INPUT", user.user_id)


@router.get("/audio/{input_id}/file/{file_type}")
def get_audioinput_file_route(
    input_id: UUID,
    file_type: str,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)

    storage: StorageProvider = get_storage()

    if file_type not in ["mp3", "m4a"]:
        raise HTTPException(BAD_REQUEST, "Invalid file type requested.")

    user = get_current_user_from_token(response, token, db)

    audio_input = (
        db.query(Input)
        .filter(Input.input_id == input_id, Input.owner_id == user.user_id, Input.input_type == "audio")
        .first()
    )
    if not audio_input:
        raise HTTPException(NOT_FOUND, "Audio input not found.")

    try:
        file_stream = storage.retrieve_file(audio_input.filepath)
    except Exception as e:
        raise HTTPException(INTERNAL_SERVER_ERROR, str(e))

    content_type, _ = mimetypes.guess_type(audio_input.filepath)
    filename = audio_input.filepath.split("/")[-1]

    log_audit(
        db,
        log_type="user",
        action="DOWNLOADED_AUDIO_INPUT_FILE",
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=input_id,
        item_name=audio_input.filename,
        endpoint=f"/inputs/audio/{input_id}/file/{file_type}",
    )

    return StreamingResponse(
        file_stream,
        media_type=content_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.put("/audio/{input_id}/rename", response_model=InputResponse, status_code=OK)
def rename_audioinput_file(
    input_id: UUID,
    new_filename: str,
    file_type: str,
    response: Response,
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)

    storage: StorageProvider = get_storage()

    audio_input = (
        db.query(Input)
        .filter(Input.input_id == input_id, Input.owner_id == user.user_id, Input.input_type == "audio")
        .first()
    )
    if not audio_input:
        raise HTTPException(NOT_FOUND, "Audio input not found.")
    
    new_path = storage.rename_file(
        old_filepath=audio_input.filepath,
        new_filename=new_filename,
        file_type=file_type,
        org_id=user.organisation_id,
        user_id=audio_input.owner_id,
        category="audioinput",
    )

    #new_path = rename_file_in_minio(
    #    old_filepath=audio_input.filepath,
    #    new_filename=new_filename,
    #    file_type=file_type,
    #    user_id=audio_input.owner_id,
    #    category="audioinput",
    #    db=db,
    #)

    audio_input.filename = new_filename
    audio_input.filepath = new_path
    db.commit()
    db.refresh(audio_input)

    log_audit(
        db,
        log_type="user",
        action="RENAMED_AUDIO_INPUT_FILE",
        actor_user_id=user.user_id,
        actor_name=f"{user.fname} {user.lname}",
        item_id=input_id,
        item_name=new_filename,
        endpoint=f"/inputs/audio/{input_id}/rename",
    )

    return audio_input
