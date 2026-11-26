# app/tests/test_user_creation_for_testing_report_generation.py

from datetime import timedelta
from app.tests.tests_imports import *
from app.models.user import User
from app.models.organisation import Organisation
from app.models.custom_report_format import CustomReportFormat
from app.utils.db import get_db

client = TestClient(app)


@pytest.mark.github_skip
def test_create_tradeshow_user_and_upload_files():

    user_response = client.post("/api/users/", json={
        "fname": "devon",
        "lname": "devson",
        "username": "devondevson123",
        "email": "devon.devonson123@example.com",
        "password": "tradeshow"
    })

    assert user_response.status_code == CREATED
    user_id = user_response.json()["user_id"]

    db = next(get_db())

    org = db.query(Organisation).first()
    assert org is not None, "Expected default organisation from startup"

    user = db.query(User).filter_by(user_id=user_id).first()
    user.organisation_id = org.organisation_id
    db.commit()

    token = create_token(
        {"sub": str(user_id)},
        timedelta(minutes=60)
    )

    client.cookies.set("access_token", token, path="/")

    default_format = (
        db.query(CustomReportFormat)
        .filter_by(
            organisation_id=org.organisation_id,
            default=True
        )
        .first()
    )

    assert default_format is not None, "Expected startup default CustomReportFormat"
    assert default_format.title == "Psychological Initial & Workplace Assessment Report"

    patients = [
        {
            "fname": "Michael",
            "lname": "Thompson",
            "dob": "1985-03-22",
            "patient_phone_number": "04 2342 8038",
            "patient_email_address": "michael_tom123@gmail.com",
            "diagnosis": "Post-Traumatic Stress Disorder (PTSD)",
            "insurance": "12345 Insurance Limited Group",
            "employer_name": "Sarah Johnson",
            "employer_phone_number": "03 9999 8888",
            "employer_company_name": "Prime Logistics Pty Ltd",
            "prior_occupation_to_incident": "Warehouse Supervisor",
            "owner_id": user_id
        },
        {
            "fname": "Samantha",
            "lname": "Lee",
            "dob": "1988-07-15",
            "patient_phone_number": "04 9987 1123",
            "patient_email_address": "samantha.lee88@gmail.com",
            "diagnosis": "Generalised Anxiety Disorder with situational depression",
            "insurance": "SafeLife Insurance Pty Ltd",
            "employer_name": "Tom Nguyen",
            "employer_phone_number": "03 9123 4455",
            "employer_company_name": "BrightWave Media",
            "prior_occupation_to_incident": "Marketing Coordinator",
            "owner_id": user_id
        },
        {
            "fname": "Daniel",
            "lname": "O'Connor",
            "dob": "1990-02-03",
            "patient_phone_number": "04 7765 9981",
            "patient_email_address": "daniel.oconnor99@gmail.com",
            "diagnosis": "PTSD and Major Depressive Episode",
            "insurance": "Horizon Care Insurance Pty Ltd",
            "employer_name": "Rachel Evans",
            "employer_phone_number": "02 8754 2290",
            "employer_company_name": "Titan Construction",
            "prior_occupation_to_incident": "Site Supervisor",
            "owner_id": user_id
        },
        {
            "fname": "Jessica",
            "lname": "Parker",
            "dob": "1992-05-21",
            "patient_phone_number": "04 3345 1122",
            "patient_email_address": "jessica.parker92@gmail.com",
            "diagnosis": "Adjustment Disorder with mild depressive symptoms",
            "insurance": "SafeHaven Insurance Pty Ltd",
            "employer_name": "Rachel Miller",
            "employer_phone_number": "03 9124 5567",
            "employer_company_name": "Silverline Financial",
            "prior_occupation_to_incident": "Accountant",
            "owner_id": user_id
        },
        {
            "fname": "Sophie",
            "lname": "Mitchell",
            "dob": "1991-09-12",
            "patient_phone_number": "04 5566 7788",
            "patient_email_address": "sophie.mitchell91@gmail.com",
            "diagnosis": "Social Anxiety Disorder",
            "insurance": "WellLife Insurance Pty Ltd",
            "employer_name": "Aaron Blake",
            "employer_phone_number": "03 9333 1122",
            "employer_company_name": "Urban Tech Solutions",
            "prior_occupation_to_incident": "Customer Service Representative",
            "owner_id": user_id
        },
        {
            "fname": "Liam",
            "lname": "Henderson",
            "dob": "1987-11-30",
            "patient_phone_number": "04 2233 4455",
            "patient_email_address": "liam.henderson87@gmail.com",
            "diagnosis": "Major Depressive Disorder",
            "insurance": "Horizon Care Insurance Pty Ltd",
            "employer_name": "Mia Thompson",
            "employer_phone_number": "02 8877 6655",
            "employer_company_name": "Global Manufacturing Co",
            "prior_occupation_to_incident": "Production Manager",
            "owner_id": user_id
        },
        {
            "fname": "Olivia",
            "lname": "Brown",
            "dob": "1994-06-05",
            "patient_phone_number": "04 7788 9900",
            "patient_email_address": "olivia.brown94@gmail.com",
            "diagnosis": "Adjustment Disorder with Anxiety",
            "insurance": "SafeHaven Insurance Pty Ltd",
            "employer_name": "James Carter",
            "employer_phone_number": "03 9456 2233",
            "employer_company_name": "BrightWave Media",
            "prior_occupation_to_incident": "Project Coordinator",
            "owner_id": user_id
        },
        {
            "fname": "Ethan",
            "lname": "Davis",
            "dob": "1989-12-19",
            "patient_phone_number": "04 6677 8899",
            "patient_email_address": "ethan.davis89@gmail.com",
            "diagnosis": "Generalised Anxiety Disorder",
            "insurance": "SafeLife Insurance Pty Ltd",
            "employer_name": "Laura White",
            "employer_phone_number": "03 9122 3344",
            "employer_company_name": "Titan Construction",
            "prior_occupation_to_incident": "Site Engineer",
            "owner_id": user_id
        },
        {
            "fname": "Chloe",
            "lname": "Wilson",
            "dob": "1993-08-23",
            "patient_phone_number": "04 8899 1122",
            "patient_email_address": "chloe.wilson93@gmail.com",
            "diagnosis": "Post-Traumatic Stress Disorder (PTSD)",
            "insurance": "WellLife Insurance Pty Ltd",
            "employer_name": "Daniel Evans",
            "employer_phone_number": "03 9888 5566",
            "employer_company_name": "Silverline Financial",
            "prior_occupation_to_incident": "Financial Analyst",
            "owner_id": user_id
        }
    ]

    patient_ids = []

    for p in patients:
        resp = client.post("/api/patients/", json=p)
        assert resp.status_code == CREATED
        patient_ids.append(resp.json()["patient_id"])

    files_to_upload = {
        "barriers_and_strategies_for_Michael_Thompson.docx": patient_ids[0],
        "Daniel_OConnor_Notes.docx": patient_ids[2],
        "Jessica_Parker_Notes.pdf": patient_ids[3],
        "Michael_Thompson_Notes.txt": patient_ids[0],
        "Recomendations_for_Michael_Thompson.pdf": patient_ids[0],
        "Samantha_Lee_Notes.pdf": patient_ids[1],
        "Samantha_Lee_Recomendations.docx": patient_ids[1],
        "Daniel_OConnor_Recommendations.docx": patient_ids[2],
    }

    for fname, patient_id in files_to_upload.items():
        with open(f"trade_show_files/{fname}", "rb") as f:

            if fname.endswith(".pdf"):
                ctype = "application/pdf"
            elif fname.endswith(".docx"):
                ctype = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
            else:
                ctype = "text/plain"

            resp = client.post(
                "/api/inputs/text",
                data={
                    "user_id": user_id,
                    "filename": fname,
                    "patient_id": str(patient_id),
                },
                files={"file": (fname, f, ctype)}
            )

            assert resp.status_code == CREATED

    print("Tradeshow user, patients, and files successfully created.")