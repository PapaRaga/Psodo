from uuid import UUID

FILE_CONFIG = {
    "markdown": {"ext": ".md", "subdir": "markdown_files"},
    "pdf": {"ext": ".pdf", "subdir": "pdf_files"},
    "docx": {"ext": ".docx", "subdir": "docx_files"},
    "txt": {"ext": ".txt", "subdir": "txt_files"},
    "mp3": {"ext": ".mp3", "subdir": "mp3_files"},
    "m4a": {"ext": ".m4a", "subdir": "m4a_files"},
}

CATEGORY_PATHS = {
    "reports": "org_{oid}/user_{uid}/reports/{subdir}/",
    "textinput": "org_{oid}/user_{uid}/textinput/{subdir}/",
    "audioinput": "org_{oid}/user_{uid}/audioinput/{subdir}/",
}


def build_path(org_id: UUID, user_id: UUID, file_type: str, category: str, filename: str):

    if file_type not in FILE_CONFIG:
        raise ValueError("Unsupported file_type")

    if category not in CATEGORY_PATHS:
        raise ValueError("Unsupported category")

    oid = str(org_id)
    uid = str(user_id)

    subdir = FILE_CONFIG[file_type]["subdir"]

    prefix = CATEGORY_PATHS[category].format(
        oid=oid,
        uid=uid,
        subdir=subdir
    )

    return f"{prefix}{filename}"
