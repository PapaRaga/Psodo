# app/services/file_sanity_service.py

from app.services.services_imports import *
import mimetypes
import re
import io
from typing import Union

# Whitelisted MIME types
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
    "audio/mpeg",
    "text/markdown",
}

# Max file size in MB
MAX_FILE_SIZE_MB = 50

# Suspicious content regex patterns for bytes
SUSPICIOUS_PATTERNS_BYTES = [
    re.compile(rb"<script", re.IGNORECASE),
    re.compile(rb"(DROP|ALTER|INSERT|DELETE|UPDATE)\s+TABLE", re.IGNORECASE),
    re.compile(rb"powershell\.exe", re.IGNORECASE),
    re.compile(rb"\bbase64,", re.IGNORECASE),
    re.compile(rb"eval\(", re.IGNORECASE),
    re.compile(rb"exec\(", re.IGNORECASE),
]

# Suspicious content regex patterns for text
SUSPICIOUS_PATTERNS_STR = [
    re.compile(r"<script", re.IGNORECASE),
    re.compile(r"(DROP|ALTER|INSERT|DELETE|UPDATE)\s+TABLE", re.IGNORECASE),
    re.compile(r"powershell\.exe", re.IGNORECASE),
    re.compile(r"\bbase64,", re.IGNORECASE),
    re.compile(r"eval\(", re.IGNORECASE),
    re.compile(r"exec\(", re.IGNORECASE),
]


def check_file_sanity(file_content: Union[bytes, str, io.BytesIO], original_filename: str) -> None:
    """
    Runs sanity checks on uploaded content before accepting it.

    Args:
        file_content (bytes | str | BytesIO): Raw file content (binary or text)
        original_filename (str): The original filename for MIME detection

    Raises:
        HTTPException(400) if the file fails validation
    """
    reasons = []

    # Convert input to bytes
    if isinstance(file_content, io.BytesIO):
        file_bytes = file_content.getvalue()
    elif isinstance(file_content, str):
        file_bytes = file_content.encode("utf-8", errors="ignore")
    elif isinstance(file_content, bytes):
        file_bytes = file_content
    else:
        raise HTTPException(status_code=BAD_REQUEST, detail="Unsupported file type")

    # 1. File size check
    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        reasons.append(f"File size exceeds {MAX_FILE_SIZE_MB}MB (got {size_mb:.2f}MB).")

    # 2. MIME type check (based on filename extension)
    mime_type, _ = mimetypes.guess_type(original_filename)
    if mime_type not in ALLOWED_MIME_TYPES:
        reasons.append(f"Disallowed MIME type: {mime_type}")

    # 3. Suspicious content scan (bytes)
    for pattern in SUSPICIOUS_PATTERNS_BYTES:
        if pattern.search(file_bytes):
            reasons.append(f"Suspicious pattern detected (binary scan): {pattern.pattern.decode(errors='ignore')}")

    # 4. Suspicious content scan (text)
    try:
        file_str = file_bytes.decode("utf-8", errors="ignore")
        for pattern in SUSPICIOUS_PATTERNS_STR:
            if pattern.search(file_str):
                reasons.append(f"Suspicious pattern detected (text scan): {pattern.pattern}")
    except Exception:
        # fail-safe: ignore decode errors
        pass

    # Final decision
    if reasons:
        raise HTTPException(
            status_code=BAD_REQUEST,
            detail={"error": "File rejected due to sanity check failure", "reasons": reasons}
        )
