# app/routes/patient_routes.py
import csv
import io
from fastapi import Form
from datetime import date
from app.routes.routes_imports import *
from app.services.admin_service import get_current_user_from_token

router = APIRouter(prefix="/patients", tags=["patients"])

@router.post("/", response_model=PatientResponse, status_code=CREATED)
def create_patient_route(response: Response, patient: PatientCreate, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)

    return create_patient(
        db, 
        patient, 
        endpoint="/patients/", 
        action="POST", 
        detail="CREATED_PATIENT"
    )

@router.get("/{patient_id}", response_model=PatientResponse)
def get_patient_route(response: Response, patient_id: UUID, db: Session = Depends(get_db), token = Depends(get_token)):
    validate_token(response, token)
    user = get_current_user_from_token(response, token, db)
    return get_patient_by_id(
        db, 
        patient_id, 
        user=user, 
        endpoint=f"/patients/{patient_id}", 
        action="GET", 
        detail="ACCESSED_PATIENT"
    )

@router.post("/upload-csv", status_code=CREATED)
def upload_patients_csv(
    response: Response,
    owner_id: UUID = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    token=Depends(get_token),
):
    validate_token(response, token)

    print("UPLOAD CSV START")
    print("Owner ID:", owner_id)
    print("Filename:", file.filename)

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=BAD_REQUEST, detail="File must be a CSV")

    try:
        contents = file.file.read().decode("utf-8")
    finally:
        file.file.close()

    print("CSV RAW CONTENTS:")
    print(contents)

    reader = csv.DictReader(io.StringIO(contents))
    print("CSV HEADERS:", reader.fieldnames)

    created_patients = []
    errors = []

    patient_num = 1

    for row_number, row in enumerate(reader, start=2):
        print(f"\nProcessing row {row_number}")
        print("Raw row:", row)

        try:
            normalized = {
                "fname": row.get("fname", "").strip(),
                "lname": row.get("lname", "").strip(),
                "dob": date.fromisoformat(row["dob"]),
                "patient_phone_number": row.get("patient_phone_number") or None,
                "patient_email_address": row.get("patient_email_address") or None,
                "diagnosis": row.get("diagnosis") or None,
                "insurance": row.get("insurance") or None,
                "owner_id": owner_id,
            }

            print("Normalized row:", normalized)

            patient_data = PatientCreate(**normalized)
            print("PatientCreate validated successfully")

            patient = create_patient(
                db, 
                patient_data, 
                endpoint="/patients/upload-csv", 
                action="POST", 
                detail=f"CREATED_PATIENT_FROM_CSV_ROW_{patient_num}"
            )
            patient_num += 1
            print("Patient created with ID:", patient.patient_id)

            created_patients.append(patient)

        except Exception as e:
            print("ERROR processing row", row_number)
            print("Exception:", repr(e))

            errors.append(
                {
                    "row": row_number,
                    "error": str(e),
                    "data": row,
                }
            )

    print("\nUPLOAD COMPLETE")
    print("Created:", len(created_patients))
    print("Failed:", len(errors))

    return {
        "created_count": len(created_patients),
        "failed_count": len(errors),
        "errors": errors,
    }
