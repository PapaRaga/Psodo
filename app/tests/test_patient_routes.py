# app/tests/test_patient_routes.py
from app.tests.tests_imports import *

client = TestClient(app)

def test_create_patient_for_existing_user():
    # Step 1: Create a user (psychologist)
    user_payload = {
        "fname": "Therapist",
        "lname": "McBrain",
        "username": "brainmaster",
        "email": "therapist@example.com",
        "password": "SecurePass123"
    }
    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED
    owner_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(owner_id)},timedelta(minutes=60))
    client.cookies.set("access_token",token, path="/")

    # Step 2: Create a patient for that user
    patient_payload = {
        "fname": "Patient",
        "lname": "Zero",
        "dob": "1993-01-15",
        "patient_phone_number": "123-456-7890",
        "patient_email_address": "patient@example.com",
        "diagnosis": "Generalized Anxiety Disorder",
        "insurance": "Blue Cross",
        "owner_id": owner_id
    }
    patient_resp = client.post("/api/patients/", json=patient_payload)
    assert patient_resp.status_code == CREATED

    data = patient_resp.json()
    assert "patient_id" in data
    assert data["fname"] == "Patient"
    assert data["owner_id"] == owner_id

def test_create_patient_with_nonexistent_owner():
    fake_owner_id = str(uuid.uuid4())
    patient_payload = {
        "fname": "Ghost",
        "lname": "Patient",
        "dob": "1993-01-15",
        "patient_phone_number": "123-345-2345",
        "patient_email_address": "fake@example.com",
        "diagnosis": "Generalized Anxiety Disorder",
        "insurance": "idk",
        "owner_id": fake_owner_id
    }
    token = create_token({"sub": "tester"},timedelta(minutes=60))
    client.cookies.set("access_token",token,path="/")

    resp = client.post("/api/patients/", json=patient_payload)
    assert resp.status_code == NOT_FOUND
    assert resp.json()["detail"] == "Owner (user) not found."

def test_create_patient_with_nonexistent_owner_invalid_token():
    fake_owner_id = str(uuid.uuid4())
    patient_payload = {
        "fname": "Ghost",
        "lname": "Patient",
        "dob": "1993-01-15",
        "patient_phone_number": "123-345-2345",
        "patient_email_address": "fake@example.com",
        "diagnosis": "Generalized Anxiety Disorder",
        "insurance": "idk",
        "owner_id": fake_owner_id
    }
    client.cookies.set("access_token", "not.a.valid.jwt", path="/")
    
    resp = client.post("/api/patients/", json=patient_payload)
    assert resp.status_code == 401
    assert resp.json()["detail"] == "Invalid token"

def test_get_patient_by_id():
    # Create a user and a patient
    user_payload = {
        "fname": "Sarah",
        "lname": "Connor",
        "username": "sconnor",
        "email": "sarah@example.com",
        "password": "SkyNet123"
    }
    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED
    owner_id = user_resp.json()["user_id"]

    patient_payload = {
        "fname": "John",
        "lname": "Connor",
        "dob": "1993-01-15",
        "patient_phone_number": "454-675-2456",
        "patient_email_address": "fake@example.com",
        "diagnosis": "Generalized Anxiety Disorder",
        "insurance": "idk",
        "owner_id": owner_id
    }

    token = create_token({"sub": str(owner_id)},timedelta(minutes=60))
    client.cookies.set("access_token",token, path="/")

    patient_resp = client.post("/api/patients/", json=patient_payload)
    assert patient_resp.status_code == CREATED
    patient_id = patient_resp.json()["patient_id"]

    # Now fetch the patient
    get_resp = client.get(f"/api/patients/{patient_id}")
    assert get_resp.status_code == OK
    data = get_resp.json()
    assert data["patient_id"] == patient_id
    assert data["owner_id"] == owner_id
    assert data["fname"] == "John"

def test_get_patient_by_invalid_id():


    user_payload = {
        "fname": "Sarah",
        "lname": "Connor",
        "username": "sconnor43233",
        "email": "sarah43233@example.com",
        "password": "SkyNet123"
    }
    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED
    owner_id = user_resp.json()["user_id"]


    token = create_token({"sub": str(owner_id)},timedelta(minutes=60))
    client.cookies.set("access_token",token, path="/")
    response = client.get(f"/api/patients/{str(uuid.uuid4())}")
    assert response.status_code == NOT_FOUND
    assert response.json()["detail"] == "Patient not found."

def test_get_patient_by_invalid_id_expired_token():


    user_payload = {
        "fname": "John",
        "lname": "Connor",
        "username": "jconnor43233",
        "email": "jconnor43233@example.com",
        "password": "SkyNet123"
    }
    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED
    owner_id = user_resp.json()["user_id"]


    token = create_token({"sub": str(owner_id)},timedelta(minutes=-1))
    client.cookies.set("access_token",token,path="/")
    response = client.get(f"/api/patients/{str(uuid.uuid4())}")
    assert response.status_code == UNAUTHORIZED
    assert response.json()["detail"] == "Token expired"


def test_upload_patients_csv():
    # Step 1: Create a user to own the patients
    user_payload = {
        "fname": "CSV",
        "lname": "Uploader",
        "username": "csvuploader",
        "email": "csvuploader@example.com",
        "password": "CsvPass123"
    }
    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED

    owner_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(owner_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Step 2: Upload CSV file
    csv_path = "example_csv_for_patient_data - Sheet1.csv"

    with open(csv_path, "rb") as f:
        files = {
            "file": (
                "patients.csv",
                f,
                "text/csv"
            )
        }
        resp = client.post(
            "/api/patients/upload-csv",
            data={"owner_id": owner_id},   # ← FIX: send owner_id
            files=files
        )

    assert resp.status_code == CREATED

    data = resp.json()

    # Step 3: Validate response structure
    assert "created_count" in data
    assert "failed_count" in data
    assert "errors" in data

    assert data["created_count"] > 0
    assert data["failed_count"] == len(data["errors"])
