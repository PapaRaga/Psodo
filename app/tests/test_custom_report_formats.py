# app/tests/test_custom_report_formats.py

import json
from app.tests.tests_imports import *

client = TestClient(app)


def auth(user_id):
    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")


def test_create_custom_report_format():
    user_resp = client.post("/api/users/", json={
        "fname": "Clara",
        "lname": "Oswald",
        "username": "impossiblegirl",
        "email": "clara.oswald@example.com",
        "password": "RunYouCleverBoy42"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    format_resp = client.post(
        "/api/customreportformats/",
        json={
            "title": "Therapy Report",
            "description": "A custom template for therapy reports",
            "createdby_id": user_id,
            "cover_page_info": json.dumps([
                {"key": "client_name", "label": "Client Name"},
                {"key": "date_of_birth", "label": "Date of Birth"},
                {"key": "claim_number", "label": "Claim Number"}
            ]),
            "sections": json.dumps([
                {
                    "id": "background_information",
                    "title": "Background Information",
                    "prompt": "Summarise the client background and presenting issues."
                },
                {
                    "id": "clinical_assessment",
                    "title": "Clinical Assessment",
                    "prompt": "Provide a structured clinical assessment."
                },
                {
                    "id": "recommendations",
                    "title": "Recommendations",
                    "prompt": "List practical and evidence-based recommendations."
                }
            ])
        }
    )

    assert format_resp.status_code == CREATED
    data = format_resp.json()

    assert data["custom_format_id"]
    assert data["title"] == "Therapy Report"
    assert data["description"] == "A custom template for therapy reports"
    assert "empty_payload" in data
    assert "template" in data

    payload = json.loads(data["empty_payload"])

    assert payload["cover_page"] == {
        "client_name": "",
        "date_of_birth": "",
        "claim_number": ""
    }

    assert payload["sections"] == {
        "background_information": "",
        "clinical_assessment": "",
        "recommendations": ""
    }


def test_get_custom_report_format_by_id():
    user_resp = client.post("/api/users/", json={
        "fname": "Danny",
        "lname": "Pink",
        "username": "dannypink",
        "email": "danny.pink@example.com",
        "password": "SoldierOn123"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    format_resp = client.post(
        "/api/customreportformats/",
        json={
            "title": "Psychological Initial & Workplace Assessment Report",
            "description": "Full structured psychological report",
            "createdby_id": user_id,
            "cover_page_info": json.dumps([{"key": "psychologist_name"}]),
            "sections": json.dumps([
                {
                    "id": "purpose_of_assessment",
                    "title": "Purpose of Assessment",
                    "prompt": "Summarise the purpose and context of the assessment."
                }
            ])
        }
    )
    assert format_resp.status_code == CREATED
    custom_format_id = format_resp.json()["custom_format_id"]

    get_resp = client.get("/api/users/me/custom_report_formats")
    assert get_resp.status_code == OK

    formats = get_resp.json()
    assert any(f["custom_format_id"] == custom_format_id for f in formats)


def test_edit_custom_report_format():
    user_resp = client.post("/api/users/", json={
        "fname": "Bill",
        "lname": "Potts",
        "username": "billpotts",
        "email": "bill.potts@example.com",
        "password": "BestFriendOfTheDoctor"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    format_resp = client.post(
        "/api/customreportformats/",
        json={
            "title": "Initial Report Template",
            "description": "Template for initial reports",
            "createdby_id": user_id,
            "cover_page_info": json.dumps([{"key": "client_name"}]),
            "sections": json.dumps([
                {
                    "id": "background_information",
                    "title": "Background Information",
                    "prompt": "Summarise the client background."
                }
            ])
        }
    )
    assert format_resp.status_code == CREATED
    custom_format_id = format_resp.json()["custom_format_id"]

    edit_resp = client.patch(
        f"/api/users/me/custom_report_formats/{custom_format_id}",
        json={
            "title": "Updated Initial Report Template",
            "description": "Updated template for initial reports"
        }
    )

    assert edit_resp.status_code == OK
    edit_data = edit_resp.json()
    assert edit_data["custom_format_id"] == custom_format_id
    assert edit_data["title"] == "Updated Initial Report Template"


def test_delete_custom_report_format_success():
    user_resp = client.post("/api/users/", json={
        "fname": "Amy",
        "lname": "Pond",
        "username": "amypond",
        "email": "amy.pond@example.com",
        "password": "RaggedyMan"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    format_resp = client.post(
        "/api/customreportformats/",
        json={
            "title": "Delete Me",
            "description": "This format will be deleted",
            "createdby_id": user_id,
            "cover_page_info": json.dumps([{"key": "client_name"}]),
            "sections": json.dumps([
                {
                    "id": "summary",
                    "title": "Summary",
                    "prompt": "Summarise the report."
                }
            ])
        }
    )
    assert format_resp.status_code == CREATED
    custom_format_id = format_resp.json()["custom_format_id"]

    delete_resp = client.delete(
        f"/api/users/me/custom_report_formats/{custom_format_id}"
    )
    assert delete_resp.status_code == NO_CONTENT


def test_delete_custom_report_format_not_found():
    user_resp = client.post("/api/users/", json={
        "fname": "Clara",
        "lname": "Oswald",
        "username": "claraoswald",
        "email": "clara@example.com",
        "password": "ImpossibleGirl"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    delete_resp = client.delete(
        "/api/users/me/custom_report_formats/00000000-0000-0000-0000-000000000000"
    )
    assert delete_resp.status_code == NOT_FOUND


def test_edit_custom_report_format_not_found():
    user_resp = client.post("/api/users/", json={
        "fname": "River",
        "lname": "Song",
        "username": "riversong",
        "email": "river.song@example.com",
        "password": "Sweetie1234"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    auth(user_id)

    edit_resp = client.patch(
        "/api/users/me/custom_report_formats/99999999-9999-9999-9999-999999999999",
        json={"title": "Updated Title"}
    )
    assert edit_resp.status_code == NOT_FOUND