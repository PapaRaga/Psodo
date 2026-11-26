# app/tests/test_admin_functionality.py
import json
from app.tests.tests_imports import *

client = TestClient(app)


def test_admin_user_management():
    from app.main.startup import create_admin_on_startup
    from app.utils.db import get_db

    db = next(get_db())
    create_admin_on_startup(db)

    admin_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychAdmin", "password": "PsychAdmin123"},
    )
    assert admin_login.status_code == OK
    client.cookies.set(
        "access_token",
        admin_login.json()["access_token"],
        path="/",
    )


    elevation_req = client.post(
        "/api/admins/request-elevation",
        json={
            "scopes": [
                "USER_MANAGEMENT",
                "USER_DEACTIVATION",
                "PASSWORD_RESET",
                "ORG_MANAGEMENT",
            ],
            "duration_minutes": 30,
        },
    )
    assert elevation_req.status_code == OK
    request_id = elevation_req.json()["request_id"]

    client.cookies.clear()
    owner_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychOwner", "password": "PsychOwner123"},
    )
    assert owner_login.status_code == OK
    client.cookies.set(
        "access_token",
        owner_login.json()["access_token"],
        path="/",
    )

    approve = client.post(f"/api/admins/approve-elevation/{request_id}")
    assert approve.status_code == OK

    client.cookies.clear()
    admin_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychAdmin", "password": "PsychAdmin123"},
    )
    assert admin_login.status_code == OK
    client.cookies.set(
        "access_token",
        admin_login.json()["access_token"],
        path="/",
    )

    user_resp = client.post(
        "/api/admins/users",
        json={
            "fname": "Clara",
            "lname": "Oswald",
            "username": "impossiblegirl2z",
            "email": "clara.oswald2z@example.com",
            "password": "RunYouCleverBoy422",
        },
    )
    assert user_resp.status_code == CREATED
    user_data = user_resp.json()
    user_id = user_data["user_id"]
    organisation_id = user_data["organisation_id"]

    client.cookies.clear()
    token = create_token({"sub": str(user_id)}, timedelta(minutes=60))
    client.cookies.set("access_token", token, path="/")

    format_resp = client.post(
        "/api/customreportformats/",
        json={
            "title": "Therapy Report",
            "description": "A custom template for therapy reports",
            "cover_page_info": json.dumps(
                [{"key": "client_name", "label": "Client Name"}]
            ),
            "sections": json.dumps(
                [{"id": "bg", "title": "Info", "prompt": "Prompt"}]
            ),
            "createdby_id": user_id,
        },
    )
    assert format_resp.status_code == CREATED
    custom_format_id = format_resp.json()["custom_format_id"]

    client.cookies.clear()
    admin_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychAdmin", "password": "PsychAdmin123"},
    )
    assert admin_login.status_code == OK
    client.cookies.set(
        "access_token",
        admin_login.json()["access_token"],
        path="/",
    )

    user_group_resp = client.post(
        "/api/admins/user-groups",
        json={
            "name": "Therapistsz",
            "description": "Therapist role group",
            "organisation_id": organisation_id,
        },
    )
    assert user_group_resp.status_code == CREATED
    user_group_id = user_group_resp.json()["user_group_id"]

    assert client.put(
        f"/api/admins/users/{user_id}/set-user-group/{user_group_id}"
    ).status_code == OK

    assert client.put(
        f"/api/admins/user-groups/{user_group_id}/custom-report-formats/{custom_format_id}"
    ).status_code == OK

    assert client.delete(
        f"/api/admins/user-groups/{user_group_id}/custom-report-formats/{custom_format_id}"
    ).status_code == OK

    assert client.put(
        f"/api/admins/organisation/custom-report-formats/{custom_format_id}"
    ).status_code == OK

    assert client.delete(
        f"/api/admins/organisation/custom-report-formats/{custom_format_id}"
    ).status_code == OK

    assert client.put(
        f"/api/admins/users/{user_id}/deactivate"
    ).status_code == OK

    assert client.post(
        f"/api/admins/users/{user_id}/reset-password",
        json={
            "new_password": "ThisIsAValidResetPassword123!"
        },
    ).status_code == OK


    client.cookies.clear()
    owner_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychOwner", "password": "PsychOwner123"},
    )
    assert owner_login.status_code == OK
    client.cookies.set(
        "access_token",
        owner_login.json()["access_token"],
        path="/",
    )

    elevations = client.get("/api/admins/elevations")
    assert elevations.status_code == OK
    elev_id = elevations.json()[0]["elevation_id"]

    assert client.post(
        f"/api/admins/revoke-elevation/{elev_id}"
    ).status_code == OK

    client.cookies.clear()
    admin_login = client.post(
        "/api/auth/token",
        data={"username": "PlPsychAdmin", "password": "PsychAdmin123"},
    )
    client.cookies.set(
        "access_token",
        admin_login.json()["access_token"],
        path="/",
    )

    fail_resp = client.put(
        f"/api/admins/user-groups/{user_group_id}/custom-report-formats/{custom_format_id}"
    )
    assert fail_resp.status_code == FORBIDDEN
