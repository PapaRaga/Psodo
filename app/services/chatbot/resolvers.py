# app/services/chatbot/resolvers.py
from typing import Any
from app.services.services_imports import *
from rapidfuzz import fuzz, process
from dataclasses import dataclass
from app.storage.aws_storage_provider import AWSStorageProvider

# Role: Entity Matching Engine
# 
# This is where your upgrade lives.
# 
# This file contains:
# 
# resolve_patient()
# resolve_report()
# resolve_textinput()
# 
# Responsibilities:
# - Normalize input
# - Try exact match
# - Try fuzzy match
# - Detect multiple candidates
# - Return structured result

# ==========================================
# Normalizers
# ==========================================


@dataclass
class ResolveResult:
    entity: Any | None = None
    score: int = 0
    requires_confirmation: bool = False

@dataclass
class MultiResolveResult:
    entities: list[Any]
    score: int = 0
    requires_confirmation: bool = False



def normalize_file_reference(ref: str) -> list[str]:
    """
    Generate common filename variations.
    Used for Report.filename and Input.filename matching.
    """
    ref = ref.strip().lower()

    return list({
        ref,
        ref.replace(" ", "_"),
        ref.replace("_", " "),
        ref.replace("-", "_"),
        ref.replace("-", " "),
    })


def normalize_report_reference(ref: str) -> list[str]:
    """
    Remove words users say that DB does not store.
    Example: "blood report pdf" → "blood"
    """
    ref = ref.lower().strip()

    stop_words = {"report", "document", "file", "pdf", "docx", "markdown", "md"}

    tokens = [t for t in ref.split() if t not in stop_words]
    base = " ".join(tokens)

    return list({
        ref,
        base,
        base.replace(" ", "_"),
        base.replace("_", " "),
    })


# ==========================================
# Resolvers
# ==========================================

def resolve_patient_by_name(name: str, db: Session, user_id: UUID) -> ResolveResult:
    """
    Attempts:
    1. Normal ILIKE match
    2. Fuzzy match using RapidFuzz
    Returns ResolveResult
    """

    name = name.strip()

    # -------------------------
    # First: Try ILIKE (fast path)
    # -------------------------
    parts = name.split(maxsplit=1)

    if len(parts) == 2:
        fname, lname = parts

        patient = (
            db.query(Patient)
            .filter(
                Patient.fname.ilike(f"%{fname}%"),
                Patient.lname.ilike(f"%{lname}%"),
            )
            .first()
        )

        if patient:
            return ResolveResult(patient, 100, False)

    fallback = (
        db.query(Patient)
        .filter(
            (Patient.fname + " " + Patient.lname).ilike(f"%{name}%")
        )
        .first()
    )

    if fallback:
        return ResolveResult(fallback, 95, False)

    # -------------------------
    # Second: Fuzzy Matching
    # -------------------------
    patients = (
        db.query(Patient)
        .filter(Patient.owner_id == user_id)
        .all()
    )

    if not patients:
        return ResolveResult(None, 0, False)

    choices = {
        f"{p.fname} {p.lname}": p
        for p in patients
    }

    match = process.extractOne(
        name,
        choices.keys(),
        scorer=fuzz.token_sort_ratio
    )

    if not match:
        return ResolveResult(None, 0, False)

    matched_name, score, _ = match

    # DEBUG output
    print("FUZZY MATCH:", matched_name, score)

    if score >= 95:
        return ResolveResult(choices[matched_name], score, False)

    if score >= 70:
        return ResolveResult(choices[matched_name], score, True)

    return ResolveResult(None, score, False)



def resolve_report_by_name(name: str, db: Session, user_id: UUID) -> MultiResolveResult:
    name = name.strip()

    file_variants = normalize_file_reference(name)
    report_variants = normalize_report_reference(name)
    variants = list(set(file_variants + report_variants))

    # -------------------------
    # First: ILIKE matching
    # -------------------------
    reports = (
        db.query(Report)
        .filter(Report.user_id == user_id,
            or_(*[
                Report.filename.ilike(f"%{v}%")
                for v in variants
            ])
        )
        .all()
    )

    if reports:
        return MultiResolveResult(reports, 100, False)

    # -------------------------
    # Fuzzy Matching
    # -------------------------
    all_reports = db.query(Report).all()

    if not all_reports:
        return MultiResolveResult([], 0, False)

    choices = {r.filename: r for r in all_reports}

    matches = process.extract(
        name,
        choices.keys(),
        scorer=fuzz.WRatio,
        limit=5,
    )

    if not matches:
        return MultiResolveResult([], 0, False)

    best_score = matches[0][1]

    matched_entities = [
        choices[m[0]]
        for m in matches
        if m[1] >= 70
    ]

    if not matched_entities:
        return MultiResolveResult([], best_score, False)

    # Strong confidence
    if best_score >= 92:
        return MultiResolveResult([matched_entities[0]], best_score, False)

    # Medium confidence → confirmation
    if best_score >= 75:
        return MultiResolveResult([matched_entities[0]], best_score, True)

    # Low confidence but multiple possible
    return MultiResolveResult(matched_entities, best_score, True)




def resolve_reports_for_patient(patient_id: int, db: Session, user_id: UUID) -> list[Report]:
    """
    Returns all reports for a patient.
    """
    return (
        db.query(Report)
        .filter(Report.patient_id == patient_id,
                Report.user_id == user_id
        ).all()
    )


def resolve_textinput_by_name(name: str, db: Session, user_id: UUID) -> MultiResolveResult:
    name = name.strip()

    variants = normalize_file_reference(name)

    text_inputs = (
        db.query(Input)
        .filter(
            Input.owner_id == user_id,
            Input.input_type == "text",
            or_(*[Input.filename.ilike(f"%{v}%") for v in variants])
        )
        .all()
    )

    if text_inputs:
        return MultiResolveResult(text_inputs, 100, False)

    all_textinputs = db.query(Input).filter(Input.input_type == "text").all()

    if not all_textinputs:
        return MultiResolveResult([], 0, False)

    choices = {t.filename: t for t in all_textinputs}

    matches = process.extract(
        name,
        choices.keys(),
        scorer=fuzz.WRatio,
        limit=5,
    )

    if not matches:
        return MultiResolveResult([], 0, False)

    best_score = matches[0][1]

    matched_entities = [
        choices[m[0]]
        for m in matches
        if m[1] >= 70
    ]

    if not matched_entities:
        return MultiResolveResult([], best_score, False)

    if best_score >= 92:
        return MultiResolveResult([matched_entities[0]], best_score, False)

    if best_score >= 75:
        return MultiResolveResult([matched_entities[0]], best_score, True)

    return MultiResolveResult(matched_entities, best_score, True)




# ==========================================
# Document Fetching
# ==========================================

def fetch_report_markdown(report: Report) -> str | None:
    """
    Pull markdown from MinIO if available.
    Returns None if unavailable.
    """
    print("REPORT ID:", report.report_id)
    print("REPORT FILE:", report.filename)
    print("MARKDOWN FILEPATH:", report.markdown_filepath)

    if not report.markdown_filepath:
        print("NO MARKDOWN FILEPATH")
        return None

    try:
        storage = AWSStorageProvider()
        bucket, object_path = report.markdown_filepath.split("/", 1)

        print("BUCKET:", bucket)
        print("OBJECT:", object_path)

        print("STORAGE BUCKET:", storage.bucket)
        print("BUCKET:", bucket)
        print("KEY:", object_path)
        
        response = storage.client.get_object(
            Bucket=bucket,
            Key=object_path,
        )
        
        content = response["Body"].read().decode("utf-8")
        print("CONTENT LENGTH:", len(content))

        return content

    except Exception as e:
        print("FETCH ERROR:", str(e))
        return None
