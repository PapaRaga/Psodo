# app/tests/test_audioinput_routes.py
# Tests for audio inputs via the unified /inputs/audio endpoints.
from app.tests.tests_imports import *
import io

client = TestClient(app)


@pytest.mark.github_skip
def test_create_and_fetch_audioinput():
    # Create user
    user_resp = client.post("/api/users/", json={
        "fname": "Alice",
        "lname": "Smith",
        "username": "alicesmith456",
        "email": "alice1@example.com",
        "password": "AlicePass456"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Create audio file to upload
    test_content = b"\x52\x49\x46\x46"  # RIFF header bytes
    test_filename = "session_audio.mp3"
    file_bytes = io.BytesIO(test_content)

    # Upload mp3
    audio_resp = client.post(
        "/api/inputs/audio",
        data={"user_id": user_id, "filename": test_filename, "duration": 120.0, "filetype": "mp3"},
        files={"file": (test_filename, file_bytes, "audio/mpeg")}
    )
    assert audio_resp.status_code == CREATED
    audio_data = audio_resp.json()
    audio_id = audio_data["input_id"]

    assert audio_data["filename"] == test_filename
    assert audio_data["owner_id"] == user_id
    assert "filepath" in audio_data

    # Fetch audio input
    get_resp = client.get(f"/api/inputs/audio/{audio_id}")
    assert get_resp.status_code == OK
    get_data = get_resp.json()
    assert get_data["filename"] == test_filename

    # Repeat for m4a
    test_filename_m4a = "session_audio.m4a"
    file_bytes_m4a = io.BytesIO(test_content)

    audio_resp_m4a = client.post(
        "/api/inputs/audio",
        data={"user_id": user_id, "filename": test_filename_m4a, "duration": 120.0, "filetype": "m4a"},
        files={"file": (test_filename_m4a, file_bytes_m4a, "audio/mp4")}
    )
    assert audio_resp_m4a.status_code == CREATED
    audio_data_m4a = audio_resp_m4a.json()
    audio_id_m4a = audio_data_m4a["input_id"]

    assert audio_data_m4a["filename"] == test_filename_m4a
    assert audio_data_m4a["owner_id"] == user_id
    assert "filepath" in audio_data_m4a

    get_resp_m4a = client.get(f"/api/inputs/audio/{audio_id_m4a}")
    assert get_resp_m4a.status_code == OK
    get_data_m4a = get_resp_m4a.json()
    assert get_data_m4a["filename"] == test_filename_m4a


@pytest.mark.github_skip
def test_rename_audioinput_filename():
    # Create user
    user_resp = client.post("/api/users/", json={
        "fname": "Bob",
        "lname": "Brown",
        "username": "bobbrown789",
        "email": "bob1@example.com",
        "password": "BobPass789"
    })
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]
    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    # Upload mp3
    test_content = b"\x52\x49\x46\x46"
    original_filename = "original_audio.mp3"
    file_bytes = io.BytesIO(test_content)

    audio_resp = client.post(
        "/api/inputs/audio",
        data={"user_id": user_id, "filename": original_filename, "duration": 150.0, "filetype": "mp3"},
        files={"file": (original_filename, file_bytes, "audio/mpeg")}
    )
    assert audio_resp.status_code == CREATED
    audio_data = audio_resp.json()
    audio_id = audio_data["input_id"]
    original_filepath = audio_data["filepath"]

    # Rename
    new_filename = "renamed_audio.mp3"
    rename_resp = client.put(
        f"/api/inputs/audio/{audio_id}/rename",
        params={"new_filename": new_filename, "file_type": "mp3"}
    )
    assert rename_resp.status_code == OK
    rename_data = rename_resp.json()

    assert rename_data["filename"] == new_filename
    assert rename_data["filepath"] != original_filepath
    assert rename_data["filepath"].endswith(new_filename)
    assert rename_data["input_id"] == audio_id

    # Repeat for m4a
    original_filename_m4a = "original_audio.m4a"
    file_bytes_m4a = io.BytesIO(test_content)

    audio_resp_m4a = client.post(
        "/api/inputs/audio",
        data={"user_id": user_id, "filename": original_filename_m4a, "duration": 150.0, "filetype": "m4a"},
        files={"file": (original_filename_m4a, file_bytes_m4a, "audio/mp4")}
    )
    assert audio_resp_m4a.status_code == CREATED
    audio_data_m4a = audio_resp_m4a.json()
    audio_id_m4a = audio_data_m4a["input_id"]
    original_filepath_m4a = audio_data_m4a["filepath"]

    new_filename_m4a = "renamed_audio.m4a"
    rename_resp_m4a = client.put(
        f"/api/inputs/audio/{audio_id_m4a}/rename",
        params={"new_filename": new_filename_m4a, "file_type": "m4a"}
    )
    assert rename_resp_m4a.status_code == OK
    rename_data_m4a = rename_resp_m4a.json()

    assert rename_data_m4a["filename"] == new_filename_m4a
    assert rename_data_m4a["filepath"] != original_filepath_m4a
    assert rename_data_m4a["filepath"].endswith(new_filename_m4a)
    assert rename_data_m4a["input_id"] == audio_id_m4a

