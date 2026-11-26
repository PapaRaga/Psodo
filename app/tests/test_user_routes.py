# app/tests/test_user_routes.py
import json
import uuid
from datetime import timedelta
from app.tests.tests_imports import *

client = TestClient(app)

def auth(user_id):
    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

# -------------------------
# USER CREATION
# -------------------------
def test_create_user():
    response = client.post("/api/users/", json={
        "fname": "Alice",
        "lname": "Smith",
        "username": "alicesmith123z",
        "email": "alicez@example.com",
        "password": "SuperSecret123"
    })

    assert response.status_code == CREATED
    data = response.json()
    assert "user_id" in data
    assert data["fname"] == "Alice"

def test_duplicate_user_creation_fails():
    user_payload = {
        "fname": "Bob",
        "lname": "Doe",
        "username": "bobdoez",
        "email": "bobz@example.com",
        "password": "password123"
    }

    response1 = client.post("/api/users/", json=user_payload)
    assert response1.status_code == CREATED

    response2 = client.post("/api/users/", json=user_payload)
    assert response2.status_code == BAD_REQUEST
    assert response2.json()["detail"] == "Email or username already in use."

# -------------------------
# CURRENT USER INFO
# -------------------------
def test_get_current_user():
    user_resp = client.post("/api/users/", json={
        "fname": "Charlie",
        "lname": "Day",
        "username": "charliedayz",
        "email": "charliez@example.com",
        "password": "AlwaysSunny!"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]
    auth(user_id)

    get_resp = client.get("/api/users/me")
    assert get_resp.status_code == OK
    data = get_resp.json()
    assert data["user_id"] == user_id
    assert data["username"] == "charliedayz"

# -------------------------
# REPORTS
# -------------------------
def test_get_reports_by_user():
    user_resp = client.post("/api/users/", json={
        "fname": "Daisy",
        "lname": "Miller",
        "username": "daisymz",
        "email": "daisyz@example.com",
        "password": "testpass123"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]
    auth(user_id)

    # Create report format
    format_resp = client.post("/api/customreportformats/", json={
        "title": "Therapy Report",
        "description": "A custom template",
        "cover_page_info": json.dumps([{"key": "client_name"}]),
        "sections": json.dumps([{"id": "bg", "title": "Info"}]),
        "createdby_id": user_id
    })
    assert format_resp.status_code == CREATED
    format_id = format_resp.json()["custom_format_id"]

    # Create patient
    patient_resp = client.post("/api/patients/", json={
        "fname": "Report",
        "lname": "Patient",
        "dob": "1990-01-01",
        "owner_id": user_id
    })
    assert patient_resp.status_code == CREATED
    patient_id = patient_resp.json()["patient_id"]

    # Create report
    report_resp = client.post("/api/reports/", json={
        "user_id": user_id,
        "custom_reportformat_id": format_id,
        "patient_id": patient_id
    })
    assert report_resp.status_code == CREATED
    report_id = report_resp.json()["report_id"]

    get_reports_resp = client.get("/api/users/me/reports")
    assert get_reports_resp.status_code == OK
    reports = get_reports_resp.json()
    assert any(r["report_id"] == report_id for r in reports)

# -------------------------
# PATIENTS
# -------------------------
def test_get_patients_by_user():
    user_resp = client.post("/api/users/", json={
        "fname": "Solo",
        "lname": "Practitioner",
        "username": "solodocz",
        "email": "soloz@example.com",
        "password": "noPatientsYet"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]
    auth(user_id)

    patient_resp = client.post("/api/patients/", json={
        "fname": "Patient",
        "lname": "Test",
        "dob": "1980-01-01",
        "owner_id": user_id
    })
    assert patient_resp.status_code == CREATED
    patient_id = patient_resp.json()["patient_id"]

    get_patients_resp = client.get("/api/users/me/patients")
    assert get_patients_resp.status_code == OK
    patients = get_patients_resp.json()
    assert any(p["patient_id"] == patient_id for p in patients)

def test_modify_and_delete_patient():
    user_resp = client.post("/api/users/", json={
        "fname": "Sar6",
        "lname": "Connor6",
        "username": "PLEASE_WORK6z",
        "email": "work6NOWz@example.com",
        "password": "SkyNet123"
    })
    user_id = user_resp.json()["user_id"]
    auth(user_id)

    patient_resp = client.post("/api/patients/", json={
        "fname": "Michael",
        "lname": "Zero6",
        "dob": "1993-01-15",
        "owner_id": user_id
    })
    patient_id = patient_resp.json()["patient_id"]

    # Modify
    patch_resp = client.patch(f"/api/users/me/patients/modify/{patient_id}", json={
        "fname": "Test",
        "lname": "WORK NOW"
    })
    assert patch_resp.status_code == OK
    data = patch_resp.json()
    assert data["fname"] == "Test"
    assert data["lname"] == "WORK NOW"

    # Delete
    delete_resp = client.delete(f"/api/users/me/patients/{patient_id}")
    assert delete_resp.status_code == NO_CONTENT