from app.tests.tests_imports import *

client = TestClient(app)

def test_getting_generation_status():
    user_payload = {
        "fname": "testing",
        "lname": "test",
        "username": "statustest",
        "email": "statustest@example.com",
        "password": "SecurePass123"
    }

    user_resp = client.post("/api/users/", json=user_payload)
    assert user_resp.status_code == CREATED
    user_id = user_resp.json()["user_id"]

    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    status_resp = client.get(f"/api/generation-status/?user_id={user_id}")

    assert status_resp.status_code == OK

    data = status_resp.json()

    assert data["progress_numerator"] == 0
    assert data["progress_denominator"] == 100