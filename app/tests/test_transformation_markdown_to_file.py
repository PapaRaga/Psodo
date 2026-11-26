# app/tests/test_transformation_markdown_to_pdf.py

import json
from app.tests.tests_imports import *

client = TestClient(app)


@pytest.mark.github_skip
def test_transformation_markdown_to_file_flow(tmp_path):

    # Step 1: Create user
    user_response = client.post("/api/users/", json={
        "fname": "Test",
        "lname": "User",
        "username": "testuser2",
        "email": "test2@example.com",
        "password": "test"
    })

    assert user_response.status_code == CREATED
    user_id = user_response.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Step 2: Create ReportFormat
    format_resp = client.post("/api/customreportformats/", json={
        "title": "Therapy Report",
        "description": "A custom template for therapy reports",
        "cover_page_info": json.dumps([{"key": "client_name", "label": "Client Name"}]),
        "sections": json.dumps([{"id": "bg", "title": "Info", "prompt": "Prompt"}]),
        "createdby_id": user_id      # <--- REQUIRED
    })
    assert format_resp.status_code == CREATED
    report_format_id = format_resp.json()["custom_format_id"]

    # Step 3: Create Patient
    patient_response = client.post("/api/patients/", json={
        "fname": "John",
        "lname": "Doe",
        "dob": "1990-01-01",
        "owner_id": user_id
    })

    assert patient_response.status_code == CREATED
    patient_id = patient_response.json()["patient_id"]

    ## Step 4: Upload markdown to MinIO
    #with open("test_markdown.md", "r", encoding="utf-8") as f:
    #    local_md_path = tmp_path / "test_markdown.md"
    #    local_md_path.write_text(f.read(), encoding="utf-8")
#
    #from app.utils.db import get_db
    #db = next(get_db())
#
    ##md_object_path = upload_file_to_minio(
    ##    user_id=user_id,
    ##    file_type="markdown",
    ##    original_filename="test_markdown",
    ##    local_path=str(local_md_path),
    ##    db=db,
    ##)
#
    ## Step 5: Create Report pointing to markdown
    #report_response = client.post("/reports/", json={
    #    "user_id": user_id,
    #    "custom_reportformat_id": report_format_id,
    #    "patient_id": patient_id,
    #    "markdown_filepath": md_object_path
    #})
#
    #assert report_response.status_code == CREATED
    #report_id = report_response.json()["report_id"]
#
    ## Step 6: Transform report -> file_type
    #for file_type, expected_field, expected_ext in [
    #    ("pdf", "pdf_filepath", ".pdf"),
    #    ("docx", "docx_filepath", ".docx"),
    #]:
#
    #    transform_response = client.post(
    #        f"/reports/transform-markdown/{report_id}/file/{file_type}"
    #    )
#
    #    assert transform_response.status_code == OK
#
    #    updated_report = transform_response.json()
#
    #    # Check correct field is updated
    #    assert updated_report[expected_field] is not None
    #    assert updated_report[expected_field].endswith(expected_ext)