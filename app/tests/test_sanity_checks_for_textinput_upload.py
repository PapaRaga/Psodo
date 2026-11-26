# app/tests/test_sanity_checks_for_textinput_upload.py

from app.tests.tests_imports import *
import io

client = TestClient(app)


@pytest.mark.github_skip
def test_sql_injection_rejected():
    """
    Attempt to upload a text file containing SQL commands.
    The sanity check should reject it.
    """
    # Step 1: Create a test user
    user_response = client.post("/api/users/", json={
        "fname": "Sanity",
        "lname": "Tester",
        "username": "sanityuser",
        "email": "sanityuser@example.com",
        "password": "testpassword"
    })
    print("User creation response:", user_response.status_code, user_response.json())
    assert user_response.status_code == 201
    user_id = user_response.json()["user_id"]

    # Step 2: Login via /auth/token to get a real JWT
    login_response = client.post(
        "/api/auth/token",
        data={"username": "sanityuser", "password": "testpassword"}
    )
    print("Login response:", login_response.status_code, login_response.json())
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Step 4: Attempt to upload a malicious SQL file
    filename = "malicious.sql.txt"
    malicious_content = r"""
    \dt
    SELECT * FROM users;
    SELECT * FROM patients;
    DROP TABLE patients;
    """
    file_bytes = io.BytesIO(malicious_content.encode("utf-8"))

    response = client.post(
        "/api/inputs/text",
        files={"file": (filename, file_bytes, "text/plain")},
        data={"user_id": user_id, "filename": filename},
        headers=headers
    )
    print("Malicious file upload response:", response.status_code, response.json())

    # Expect 400 Bad Request due to sanity check
    assert response.status_code == 400
    detail = response.json().get("detail")
    assert any("Suspicious pattern detected" in reason for reason in detail["reasons"])


@pytest.mark.github_skip
def test_safe_sql_like_text_passes():
    """
    Upload a harmless text that contains SQL-like words, sanity check should pass.
    """
    # Step 1: Create a test user
    user_response = client.post("/api/users/", json={
        "fname": "Safe",
        "lname": "Tester",
        "username": "safesqluser",
        "email": "safesqluser@example.com",
        "password": "testpassword"
    })
    print("User creation response:", user_response.status_code, user_response.json())
    assert user_response.status_code == 201
    user_id = user_response.json()["user_id"]

    # Step 2: Login via /auth/token
    login_response = client.post(
        "/api/auth/token",
        data={"username": "safesqluser", "password": "testpassword"}
    )
    print("Login response:", login_response.status_code, login_response.json())
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}


    # Step 4: Upload a safe file
    filename = "safe_text.txt"
    safe_content = "This document explains how to SELECT data in SQL for learning purposes."
    file_bytes = io.BytesIO(safe_content.encode("utf-8"))

    response = client.post(
        "/api/inputs/text",
        files={"file": (filename, file_bytes, "text/plain")},
        data={"user_id": user_id, "filename": filename},
        headers=headers
    )
    print("Safe file upload response:", response.status_code, response.json())

    # Expect success (201 Created)
    assert response.status_code == 201
    json_data = response.json()
    assert json_data["filename"] == filename
    assert "SELECT data" in json_data["content"]
