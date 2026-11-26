# app/services/system_seeder.py
import os
import logging

from sqlalchemy.orm import Session
from app.models.user import User
from app.models.organisation import Organisation
from app.models.patient import Patient
from app.services.authentication_service import get_password_hash

logger = logging.getLogger(__name__)

SYSTEM_ORG_NAME = "SYSTEM_ORG"

TEST_ORGANISATIONS = [
    {
        "name": "TEST_ORG_1",
        "users": [
            {
                "fname": "Tester",
                "lname": "One",
                "username": "tester1",
                "email": "tester1@test.com",
                "password": "hello12",
                "role": "org_owner",
            },
            {
                "fname": "User",
                "lname": "One",
                "username": "user1",
                "email": "user1@test.com",
                "password": "hello12",
                "role": "user",
            },
        ],
    },
    {
        "name": "TEST_ORG_2",
        "users": [
            {
                "fname": "Tester",
                "lname": "Two",
                "username": "tester2",
                "email": "tester2@test.com",
                "password": "hello12",
                "role": "org_owner",
            },
            {
                "fname": "User",
                "lname": "Two",
                "username": "user2",
                "email": "user2@test.com",
                "password": "hello12",
                "role": "user",
            },
        ],
    },
]

SYSTEM_USERS = [
    {
        "fname": "SYSTEM",
        "lname": "ORG_OWNER_243",
        "username": "SYSTEM_ORG_OWNER_243891",
        "email": "system_org_owner_243891@system.psodo.internal",
        "password": os.getenv("SYSTEM_ORG_OWNER_PASSWORD"),
        "role": "org_owner",
    },
    {
        "fname": "SYSTEM",
        "lname": "ADMIN_243",
        "username": "SYSTEM_ADMIN_243891",
        "email": "system_admin_243891@system.psodo.internal",
        "password": os.getenv("SYSTEM_ADMIN_PASSWORD"),
        "role": "org_admin",
    },
    {
        "fname": "SYSTEM",
        "lname": "USER_243",
        "username": "SYSTEM_USER_243891",
        "email": "system_user_243891@system.psodo.internal",
        "password": os.getenv("SYSTEM_USER_PASSWORD"),
        "role": "user",
    },
    {
        "fname": "Willy",
        "lname": "Wonka",
        "username": "WillyWonka",
        "email": "willywonka@system.psodo.internal",
        "password": "12345",
        "role": "user",
    },
    {
        "fname": "Hey",
        "lname": "There",
        "username": "HeyThere",
        "email": "heythere@system.psodo.internal",
        "password": "123456",
        "role": "user",
    },
]

SYSTEM_PATIENTS = [
    {
        "fname": "Michael", "lname": "Thompson",
        "dob": "1985-03-22",
        "patient_phone_number": "04 2342 8038",
        "patient_email_address": "michael_tom123@gmail.com",
        "diagnosis": "Post-Traumatic Stress Disorder (PTSD)",
        "insurance": "12345 Insurance Limited Group",
        "employer_name": "Sarah Johnson",
        "employer_phone_number": "03 9999 8888",
        "employer_company_name": "Prime Logistics Pty Ltd",
        "prior_occupation_to_incident": "Warehouse Supervisor",
    },
    {
        "fname": "Samantha", "lname": "Lee",
        "dob": "1988-07-15",
        "patient_phone_number": "04 9987 1123",
        "patient_email_address": "samantha.lee88@gmail.com",
        "diagnosis": "Generalised Anxiety Disorder with situational depression",
        "insurance": "SafeLife Insurance Pty Ltd",
        "employer_name": "Tom Nguyen",
        "employer_phone_number": "03 9123 4455",
        "employer_company_name": "BrightWave Media",
        "prior_occupation_to_incident": "Marketing Coordinator",
    },
    {
        "fname": "Daniel", "lname": "O'Connor",
        "dob": "1990-02-03",
        "patient_phone_number": "04 7765 9981",
        "patient_email_address": "daniel.oconnor99@gmail.com",
        "diagnosis": "PTSD and Major Depressive Episode",
        "insurance": "Horizon Care Insurance Pty Ltd",
        "employer_name": "Rachel Evans",
        "employer_phone_number": "02 8754 2290",
        "employer_company_name": "Titan Construction",
        "prior_occupation_to_incident": "Site Supervisor",
    },
    {
        "fname": "Jessica", "lname": "Parker",
        "dob": "1992-05-21",
        "patient_phone_number": "04 3345 1122",
        "patient_email_address": "jessica.parker92@gmail.com",
        "diagnosis": "Adjustment Disorder with mild depressive symptoms",
        "insurance": "SafeHaven Insurance Pty Ltd",
        "employer_name": "Rachel Miller",
        "employer_phone_number": "03 9124 5567",
        "employer_company_name": "Silverline Financial",
        "prior_occupation_to_incident": "Accountant",
    },
    {
        "fname": "Sophie", "lname": "Mitchell",
        "dob": "1991-09-12",
        "patient_phone_number": "04 5566 7788",
        "patient_email_address": "sophie.mitchell91@gmail.com",
        "diagnosis": "Social Anxiety Disorder",
        "insurance": "WellLife Insurance Pty Ltd",
        "employer_name": "Aaron Blake",
        "employer_phone_number": "03 9333 1122",
        "employer_company_name": "Urban Tech Solutions",
        "prior_occupation_to_incident": "Customer Service Representative",
    },
    {
        "fname": "Liam", "lname": "Henderson",
        "dob": "1987-11-30",
        "patient_phone_number": "04 2233 4455",
        "patient_email_address": "liam.henderson87@gmail.com",
        "diagnosis": "Major Depressive Disorder",
        "insurance": "Horizon Care Insurance Pty Ltd",
        "employer_name": "Mia Thompson",
        "employer_phone_number": "02 8877 6655",
        "employer_company_name": "Global Manufacturing Co",
        "prior_occupation_to_incident": "Production Manager",
    },
    {
        "fname": "Olivia", "lname": "Brown",
        "dob": "1994-06-05",
        "patient_phone_number": "04 7788 9900",
        "patient_email_address": "olivia.brown94@gmail.com",
        "diagnosis": "Adjustment Disorder with Anxiety",
        "insurance": "SafeHaven Insurance Pty Ltd",
        "employer_name": "James Carter",
        "employer_phone_number": "03 9456 2233",
        "employer_company_name": "BrightWave Media",
        "prior_occupation_to_incident": "Project Coordinator",
    },
    {
        "fname": "Ethan", "lname": "Davis",
        "dob": "1989-12-19",
        "patient_phone_number": "04 6677 8899",
        "patient_email_address": "ethan.davis89@gmail.com",
        "diagnosis": "Generalised Anxiety Disorder",
        "insurance": "SafeLife Insurance Pty Ltd",
        "employer_name": "Laura White",
        "employer_phone_number": "03 9122 3344",
        "employer_company_name": "Titan Construction",
        "prior_occupation_to_incident": "Site Engineer",
    },
    {
        "fname": "Chloe", "lname": "Wilson",
        "dob": "1993-08-23",
        "patient_phone_number": "04 8899 1122",
        "patient_email_address": "chloe.wilson93@gmail.com",
        "diagnosis": "Post-Traumatic Stress Disorder (PTSD)",
        "insurance": "WellLife Insurance Pty Ltd",
        "employer_name": "Daniel Evans",
        "employer_phone_number": "03 9888 5566",
        "employer_company_name": "Silverline Financial",
        "prior_occupation_to_incident": "Financial Analyst",
    },
]

"""
def _reset_system_user_data(db: Session, user: User):
    
    Wipe all data associated with a system user.
    
    Because User.patients, User.reports, User.inputs and User.custom_report_formats
    all have cascade='all, delete-orphan', expunging them from the relationship
    collections and committing is enough — SQLAlchemy handles the deletes including
    the report_input_association join table entries.
    
    user.patients.clear()
    user.reports.clear()
    user.inputs.clear()
    user.custom_report_formats.clear()
    db.commit()
    logger.info(f"[SYSTEM SEEDER] Cleared all data for {user.username}")
"""

def get_or_create_organisation(db: Session, name: str):
    org = (
        db.query(Organisation)
        .filter_by(organisation_name=name)
        .first()
    )

    if org:
        return org

    org = Organisation(
        organisation_name=name,
        max_users=100,
        grace_percent=0,
    )

    db.add(org)
    db.commit()
    db.refresh(org)

    logger.info(f"[SEEDER] Created organisation {name}")

    return org

def seed_test_organisations_and_users(db: Session):

    for organisation_data in TEST_ORGANISATIONS:

        org = get_or_create_organisation(
            db,
            organisation_data["name"]
        )

        for u in organisation_data["users"]:

            existing = (
                db.query(User)
                .filter_by(username=u["username"])
                .first()
            )

            if existing:
                logger.info(
                    f"[SEEDER] User {u['username']} already exists"
                )
                continue

            password = u["password"]

            if not password:
                logger.warning(
                    f"[SEEDER] Password missing for {u['username']} — skipping"
                )
                continue

            new_user = User(
                fname=u["fname"],
                lname=u["lname"],
                username=u["username"],
                email=u["email"],
                password=get_password_hash(password),
                role=u["role"],
                organisation_id=org.organisation_id,
            )

            db.add(new_user)
            db.commit()
            db.refresh(new_user)

            logger.info(
                f"[SEEDER] Created {u['username']} "
                f"in {org.organisation_name}"
            )

def _seed_patients_for_user(db: Session, user: User):
    """Create the standard system patient set for a given user."""
    from datetime import date

    existing_patient = (
        db.query(Patient)
        .filter(Patient.owner_id == user.user_id)
        .first()
    )

    if existing_patient:
        logger.info(
            f"[SYSTEM SEEDER] {user.username} already has patients. Skipping patient seed."
        )
        return

    for p in SYSTEM_PATIENTS:
        # Use username suffix to keep emails unique across system users
        suffix = user.username.lower()
        patient = Patient(
            fname=p["fname"],
            lname=p["lname"],
            dob=date.fromisoformat(p["dob"]),
            # Namespace phone/email per system user to avoid unique constraint clashes
            patient_phone_number=f"{p['patient_phone_number']} ({suffix})",
            patient_email_address=f"{suffix}_{p['patient_email_address']}",
            diagnosis=p["diagnosis"],
            insurance=p["insurance"],
            employer_name=p["employer_name"],
            employer_phone_number=p["employer_phone_number"],
            employer_company_name=p["employer_company_name"],
            prior_occupation_to_incident=p["prior_occupation_to_incident"],
            owner_id=user.user_id,
        )
        db.add(patient)

    db.commit()
    logger.info(f"[SYSTEM SEEDER] Seeded {len(SYSTEM_PATIENTS)} patients for {user.username}")


def seed_system_org_and_users(db: Session):
    # ── 1. Ensure SYSTEM_ORG exists ──────────────────────────────────────────
    org = db.query(Organisation).filter_by(
        organisation_name=SYSTEM_ORG_NAME
    ).first()

    if not org:
        org = Organisation(
            organisation_name=SYSTEM_ORG_NAME,
            max_users=10000,
            grace_percent=0,
        )
        db.add(org)
        db.commit()
        db.refresh(org)
        logger.info("[SYSTEM SEEDER] Created SYSTEM_ORG")
    else:
        logger.info("[SYSTEM SEEDER] SYSTEM_ORG already exists")

    # ── 2. Create or reset each system user ──────────────────────────────────
    for u in SYSTEM_USERS:
        password = u["password"]
        if not password:
            logger.warning(
                f"[SYSTEM SEEDER] Password env var missing for {u['username']} — skipping"
            )
            continue

        existing = db.query(User).filter_by(username=u["username"]).first()

        if existing:
            """
            _reset_system_user_data(db, existing)
            """
            logger.info(f"[SYSTEM SEEDER] {u['username']} already exists")
            _seed_patients_for_user(db, existing)
            
        else:
            new_user = User(
                fname=u["fname"],
                lname=u["lname"],
                username=u["username"],
                email=u["email"],
                password=get_password_hash(password),
                role=u["role"],
                organisation_id=org.organisation_id,
            )
            db.add(new_user)
            db.commit()
            db.refresh(new_user)
            _seed_patients_for_user(db, new_user)
            logger.info(f"[SYSTEM SEEDER] Created and seeded {u['username']}")
