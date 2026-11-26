import json
import io

from app.tests.tests_imports import *
from app.utils.db import get_db

client = TestClient(app)


def test_create_and_fetch_report():

    # Step 1: Create user
    user_resp = client.post("/api/users/", json={
        "fname": "Doctor",
        "lname": "Who",
        "username": "timelord",
        "email": "who@example.com",
        "password": "TARDIS123"
    })

    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Step 2: Create Report Format
    format_resp = client.post("/api/customreportformats/", json={
        "title": "Therapy Report",
        "description": "A custom template for therapy reports",
        "createdby_id": user_id,
        "cover_page_info": json.dumps([
            {"key": "client_name", "label": "Client Name"}
        ]),
        "sections": json.dumps([
            {"id": "bg", "title": "Info", "prompt": "Prompt"}
        ])
    })

    assert format_resp.status_code == CREATED
    format_id = format_resp.json()["custom_format_id"]

    # Step 3: Create a patient
    patient_resp = client.post("/api/patients/", json={
        "fname": "Amy",
        "lname": "Pond",
        "dob": "1998-05-15",
        "owner_id": user_id
    })

    assert patient_resp.status_code == CREATED
    patient_id = patient_resp.json()["patient_id"]

    # Step 4: Create report
    report_resp = client.post("/api/reports/", json={
        "user_id": user_id,                   # <--- REQUIRED
        "custom_reportformat_id": format_id,
        "patient_id": patient_id
    })

    assert report_resp.status_code == CREATED
    report_data = report_resp.json()

    assert "report_id" in report_data
    assert report_data["patient_id"] == patient_id

    # Step 5: Fetch the report
    fetched = client.get(f"/api/reports/{report_data['report_id']}")
    assert fetched.status_code == OK

    fetched_data = fetched.json()

    assert fetched_data["report_id"] == report_data["report_id"]
    assert fetched_data["patient_id"] == patient_id


@pytest.mark.github_skip
def test_rename_report_file(tmp_path):

    # --- Setup user ---
    user_resp = client.post("/api/users/", json={
        "fname": "Doctor",
        "lname": "Who",
        "username": "timelord2",
        "email": "who2@example.com",
        "password": "TARDIS321"
    })

    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # --- Create report format ---
    format_resp = client.post("/api/customreportformats/", json={
        "title": "Therapy Report",
        "description": "A custom template for therapy reports",
        "createdby_id": user_id,
        "cover_page_info": json.dumps([
            {"key": "client_name", "label": "Client Name"}
        ]),
        "sections": json.dumps([
            {"id": "bg", "title": "Info", "prompt": "Prompt"}
        ])
    })

    assert format_resp.status_code == CREATED
    format_id = format_resp.json()["custom_format_id"]

    # --- Create patient ---
    patient_resp = client.post("/api/patients/", json={
        "fname": "Clara",
        "lname": "Oswald",
        "dob": "1992-11-23",
        "owner_id": user_id
    })

    assert patient_resp.status_code == CREATED
    patient_id = patient_resp.json()["patient_id"]

    # --- Create report ---
    report_resp = client.post("/api/reports/", json={
        "user_id": user_id,                  # <--- REQUIRED
        "custom_reportformat_id": format_id,
        "patient_id": patient_id
    })

    assert report_resp.status_code == CREATED
    report_id = report_resp.json()["report_id"]

    ## --- Update DB manually for test ---
    #db = next(get_db())
#
    #original_filename = "report.pdf"
#
    #new_pdf_path = upload_file_to_minio(
    #    user_id,
    #    "pdf",
    #    original_filename,
    #    file_buffer=io.BytesIO(b"PDF content"),
    #    db=db,
    #)
#
    #from app.models.report import Report
#
    #report = db.query(Report).filter(Report.report_id == report_id).first()
    #report.pdf_filepath = new_pdf_path
#
    #db.commit()
    #db.refresh(report)
#
    ## --- Rename file ---
    #renamed_filename = "renamed_report.pdf"
#
    #rename_resp = client.put(
    #    f"/reports/{report_id}/file/pdf/rename-file",
    #    params={
    #        "new_filename": renamed_filename,
    #        "filepath": new_pdf_path
    #    }
    #)
#
    #assert rename_resp.status_code == OK
#
    #renamed_data = rename_resp.json()
#
    #assert renamed_data["pdf_filepath"].endswith(renamed_filename)
    #assert renamed_data["pdf_filepath"] != new_pdf_path
#
    #obj = retrieve_file_from_minio(renamed_data["pdf_filepath"])
    #content = obj.read()
#
    #assert content == b"PDF content"