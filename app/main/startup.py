# app/main/startup.py
from pathlib import Path
from app.models.custom_report_format import CustomReportFormat
import json
import time
import os
import logging
from app.services.system_seeder import seed_system_org_and_users, seed_test_organisations_and_users
from sqlalchemy.exc import OperationalError
from app.utils.db import Base, engine, get_db
from app.models import *  # ensure models are registered
from sqlalchemy.orm import configure_mappers
configure_mappers()  # configure all mappers
from sqlalchemy.orm import Session
from app.services.authentication_service import get_password_hash
from app.services.custom_report_format_service import create_custom_report_format
from app.schemas.custom_report_format import CustomReportFormatCreate


from dotenv import load_dotenv

env = os.getenv("ENVIRONMENT", "local").lower()

if env != "production":
    load_dotenv()

logger = logging.getLogger("startup")
logging.basicConfig(level=logging.INFO)

MAX_DB_RETRIES = 10
RETRY_DELAY = 2  # seconds
CREATE_TABLES = os.getenv("DISABLE_TABLE_CREATION", "false").lower() != "true"
ENVIRONMENT = os.getenv("ENVIRONMENT", "production").lower()
IS_LOCAL_DEV = ENVIRONMENT in ("local", "development", "dev")


def create_admin_on_startup(db: Session):
    org_name = os.getenv("ORGANISATION_NAME", "Default Org")
    admin_username = os.getenv("ADMIN_USERNAME")
    admin_password = os.getenv("ADMIN_PASSWORD")
    owner_username = os.getenv("OWNER_USERNAME")
    owner_password = os.getenv("OWNER_PASSWORD")
    max_users = int(os.getenv("MAX_USERS", "10"))
    grace_percent = int(os.getenv("GRACE_PERCENT", "0"))

    logger.info("[DEBUG] Starting admin creation process...")
    logger.info(f"[DEBUG] Admin username: {admin_username}, Admin password: {admin_password}")
    logger.info(f"[DEBUG] Owner username: {owner_username}, Owner password: {owner_password}")

    # Create org if not exists
    org = db.query(Organisation).filter_by(organisation_name=org_name).first()
    if not org:
        logger.info(f"[DEBUG] Organisation '{org_name}' does not exist. Creating...")
        org = Organisation(organisation_name=org_name, max_users=max_users, grace_percent=grace_percent)
        db.add(org)
        db.commit()
        db.refresh(org)
        logger.info(f"[DEBUG] Organisation '{org_name}' created.")

    # Create org_admin user if not exists
    existing_admin = (
        db.query(User)
        .filter_by(organisation_id=org.organisation_id, role="org_admin")
        .first()
    )
    if not existing_admin and admin_username and admin_password:
        logger.info("[DEBUG] org_admin does not exist. Creating...")
        hashed_pw = get_password_hash(admin_password)
        admin = User(
            organisation_id=org.organisation_id,
            fname="Admin",
            lname="User",
            username=admin_username,
            email=f"{admin_username}@internal.com",
            password=hashed_pw,
            role="org_admin",
        )
        db.add(admin)
        db.commit()
        logger.info("[DEBUG] org_admin created successfully.")
    else:
        logger.info("[DEBUG] org_admin already exists or credentials missing. Skipping creation.")

    # Create owner if not exists and credentials provided
    if owner_username and owner_password:
        existing_owner = (
            db.query(User)
            .filter_by(organisation_id=org.organisation_id, role="org_owner")
            .first()
        )
        if not existing_owner:
            logger.info("[DEBUG] Owner does not exist. Creating...")
            hashed_pw_owner = get_password_hash(owner_password)
            owner = User(
                organisation_id=org.organisation_id,
                fname="Owner",
                lname="User",
                username=owner_username,
                email=f"{owner_username}@internal.com",
                password=hashed_pw_owner,
                role="org_owner",
            )
            db.add(owner)
            db.commit()
            logger.info("[DEBUG] Owner created successfully.")
        else:
            logger.info("[DEBUG] Owner already exists. Skipping creation.")

    owner = (
        db.query(User)
        .filter_by(organisation_id=org.organisation_id, role="org_owner")
        .first()
    )

    if owner:
        seed_default_report_formats(db, org, owner)


def wait_for_database():
    """Wait for DB to be available and create tables if needed."""
    for attempt in range(1, MAX_DB_RETRIES + 1):
        try:
            logger.info(f"[DB INIT] Attempt {attempt} to connect and create tables...")
            Base.metadata.create_all(bind=engine)
            logger.info("[DB INIT] Tables created.")
            if IS_LOCAL_DEV:
                logger.info("[DB INIT] Running in local development mode — creating default admin users")
                db = next(get_db())
                create_admin_on_startup(db)
            else:
                logger.info("[DB INIT] Running in production mode — skipping default admin creation")

            seed_system_org_and_users(next(get_db()))
            seed_test_organisations_and_users(next(get_db()))

            # Always seed default report formats into SYSTEM_ORG
            db = next(get_db())
            org = db.query(Organisation).filter_by(organisation_name="SYSTEM_ORG").first()
            owner = db.query(User).filter_by(username="SYSTEM_ORG_OWNER_243891").first() if org else None
            if org and owner:
                seed_default_report_formats(db, org, owner)
            else:
                logger.warning("[DB INIT] Could not seed default report formats — SYSTEM_ORG or SYSTEM_ORG_OWNER_243891 not found")
            return
        except OperationalError as e:
            logger.warning(f"[DB INIT] Database not ready (attempt {attempt}): {e}")
            time.sleep(RETRY_DELAY)

    logger.error("[DB INIT] Failed to connect after multiple attempts.")
    raise RuntimeError("Database not available")

def load_and_unwrap_json(path: Path, expected_key: str) -> str:
    """
    Loads a JSON file that is expected to be shaped like:
    [
      { expected_key: [...] }
    ]
    and returns json.dumps([...])
    """
    if not path.exists():
        raise RuntimeError(f"Missing required default format file: {path}")

    raw = json.loads(path.read_text(encoding="utf-8"))

    if not isinstance(raw, list) or not raw:
        raise RuntimeError(f"{path} must be a non-empty JSON array")

    root_obj = raw[0]

    if expected_key not in root_obj:
        raise RuntimeError(
            f"{path} missing required key '{expected_key}'"
        )

    return json.dumps(root_obj[expected_key])


def get_default_format_titles() -> list[str]:
    raw = os.getenv("DEFAULT_FORMATS", "[]")
    try:
        titles = json.loads(raw)
        if not isinstance(titles, list):
            raise ValueError
        return titles
    except (json.JSONDecodeError, ValueError):
        raise RuntimeError("DEFAULT_FORMATS must be a valid JSON array of strings")


def title_to_folder(title: str) -> str:
    return title.replace(" ", "_")


def load_file(path: Path) -> str:
    if not path.exists():
        raise RuntimeError(f"Missing required default format file: {path}")
    return path.read_text(encoding="utf-8").strip()


def seed_default_report_formats(
    db: Session,
    organisation: Organisation,
    owner: User
):
    titles = get_default_format_titles()
    DEFAULT_FORMAT_ROOT = Path("DEFAULT_FORMAT_FILES")

    if not titles:
        logger.info("[STARTUP] No DEFAULT_FORMATS specified — skipping")
        return

    for title in titles:
        folder_name = title_to_folder(title)
        format_dir = DEFAULT_FORMAT_ROOT / folder_name

        if not format_dir.exists():
            raise RuntimeError(
                f"Default format '{title}' listed in DEFAULT_FORMATS "
                f"but folder '{format_dir}' does not exist"
            )

        existing = (
            db.query(CustomReportFormat)
            .filter_by(
                organisation_id=organisation.organisation_id,
                title=title,
                default=True
            )
            .first()
        )

        if existing:
            logger.info(f"[STARTUP] Default format '{title}' already exists — skipping")
            continue

        logger.info(f"[STARTUP] Seeding default format: {title}")

        create_payload = CustomReportFormatCreate(
        title=title,
        description=load_file(format_dir / "description.json"),
        cover_page_info=load_and_unwrap_json(
            format_dir / "cover_page_info.json",
            "cover_page_info"
        ),
        sections=load_and_unwrap_json(
            format_dir / "sections.json",
            "sections"
        ),
        createdby_id=owner.user_id,
        organisation_id=organisation.organisation_id,
        default=True
        )


        new_format = create_custom_report_format(
            db, 
            create_payload, 
            "SYSTEM", 
            "SYSTEM", 
            "SYSTEM"
        )

        # Explicitly enforce default flag
        new_format.default = True
        db.commit()
