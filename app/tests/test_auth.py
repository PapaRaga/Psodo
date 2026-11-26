# app/tests/test_auth.py
from app.tests.tests_imports import *
from app.utils.db import SessionLocal
from app.services.authentication_service import *

client = TestClient(app)
response = client.post("/api/users/", json={
        "fname": "Boby",
        "lname": "Doey",
        "username": "bobdoe1",
        "email": "boby@example.com",
        "password": "password1234"
    })

def test_password_verify():
    password = "password1234"
    hashed = get_password_hash(password)
    assert verify_password(password,hashed) is True
    assert verify_password("wrong",hashed) is False


def test_user_authenticate_correct():
    password = "password1234"
    username = "bobdoe1"
    db = SessionLocal() 
    try:
        user = authenticate(db,username,password)
        assert user.username == username 

    finally:
        db.close()

def test_user_authenticate_wrong_password():
    username = "bobdoe1"
    db = SessionLocal()
    try:

        with pytest.raises(HTTPException) as exc:
            authenticate(db,username,"wrong")
        assert exc.value.status_code == UNAUTHORIZED    

    finally:
        db.close()

def test_user_authenticate_wrong_username():
    password = "password1234"
    db = SessionLocal()
    try:
        
        with pytest.raises(HTTPException) as exc:
            authenticate(db,"wrong",password)
        assert exc.value.status_code == NOT_FOUND

    finally:
        db.close()

def test_create_token():
    data = {"sub":"test"}
    token = create_token(data.copy(),expires_delta=timedelta(minutes=2)) #create token successfully
    payload = jwt.decode(token,SECRET_KEY,algorithms=[ALGORITHM])
    assert payload["sub"] == "test"
    assert "exp" in payload
    exp = datetime.fromtimestamp(payload["exp"],tz=timezone.utc)
    now = datetime.now(timezone.utc)
    assert now < exp <= now + timedelta(minutes=2,seconds=1)

def test_post_token_success():
    response = client.post("/api/auth/token/",data={
        "username": "bobdoe1", 
        "password" : "password1234"}
        )
    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert "access_token" in body and body["token_type"] == "bearer"
    assert client.cookies.get("access_token") is not None

def test_post_token_fail():
    response = client.post("/api/auth/token/",data={
        "username": "bobdoe1", 
        "password" : "wrong"}
        )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED  

def authenticate_me():
    db = SessionLocal()
    try:
        response = client.post("/api/auth/authenticate/", data={
            "username": "bobdoe1", 
            "password" : "password1234"
        })
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["username"] == "bobdoe1"
        assert "email" in response.json()
    finally:
        db.close()
