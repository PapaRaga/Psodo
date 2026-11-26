# app/tests/test_textinput_routes.py
# Tests for text inputs via the unified /inputs/text endpoints.
from app.tests.tests_imports import *
import io

client = TestClient(app)

@pytest.mark.github_skip
def test_create_and_fetch_textinput(tmp_path):
    # Create user
    user_resp = client.post("/api/users/", json={
        "fname": "John",
        "lname": "Jones",
        "username": "johnjones123",
        "email": "JJ123@example.com",
        "password": "JJiscool321"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Create text file to upload
    test_content = "Initial assessment notes."
    test_filename = "assessment_notes.txt"
    file_bytes = io.BytesIO(test_content.encode("utf-8"))

    # Upload file as text input
    text_resp = client.post(
        "/api/inputs/text",
        data={"user_id": user_id, "filename": test_filename},
        files={"file": (test_filename, file_bytes, "text/plain")}
    )
    assert text_resp.status_code == CREATED
    text_data = text_resp.json()
    text_id = text_data["input_id"]

    assert text_data["filename"] == test_filename
    assert text_data["content"].strip() == test_content
    assert text_data["owner_id"] == user_id
    assert "filepath" in text_data

    # Fetch text input
    get_resp = client.get(f"/api/inputs/text/{text_id}")
    assert get_resp.status_code == OK
    get_data = get_resp.json()
    assert get_data["content"].strip() == test_content
    assert get_data["filename"] == test_filename

@pytest.mark.github_skip
def test_rename_textinput_file(tmp_path):
    # --- Setup: create user and text input ---
    user_resp = client.post("/api/users/", json={
        "fname": "Jane",
        "lname": "Doe",
        "username": "janedoe123",
        "email": "jane@example.com",
        "password": "SecurePass1"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]
    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    test_content = "Initial notes"
    original_filename = "notes.txt"
    file_bytes = io.BytesIO(test_content.encode("utf-8"))

    text_resp = client.post(
        "/api/inputs/text",
        data={"user_id": user_id, "filename": original_filename},
        files={"file": (original_filename, file_bytes, "text/plain")}
    )
    assert text_resp.status_code == CREATED
    text_data = text_resp.json()
    text_id = text_data["input_id"]
    original_filepath = text_data["filepath"]

    # --- Rename the file ---
    new_filename = "renamed_notes.txt"
    rename_resp = client.put(
        f"/api/inputs/text/{text_id}/rename",
        params={"new_filename": new_filename, "file_type": "txt"}
    )
    assert rename_resp.status_code == OK
    renamed_data = rename_resp.json()

    # --- Assertions ---
    assert renamed_data["filename"] == new_filename
    assert renamed_data["filepath"] != original_filepath
    assert renamed_data["filepath"].endswith(new_filename)