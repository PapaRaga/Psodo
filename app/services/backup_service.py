# app/services/backup_service.py

import asyncio
import os
from datetime import datetime
import logging
import psycopg2
from psycopg2 import sql
from minio import Minio
from uuid import UUID
import subprocess

logger = logging.getLogger("backup")
logging.basicConfig(level=logging.INFO)

BACKUP_DIR = "/psodo/backups"
POSTGRES_HOST = os.getenv("POSTGRES_CONTAINER", "postgres-db")
POSTGRES_DB = os.getenv("POSTGRES_DB", "root")
POSTGRES_USER = os.getenv("POSTGRES_USER", "mcproot")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "secretpassword")
S3_ENDPOINT = os.getenv("S3_ENDPOINT", "").strip()
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID", "minioadmin")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY", "minioadmin")
MINIO_SECURE = os.getenv("MINIO_SECURE", "false").lower() == "true"
MINIO_BUCKET = os.getenv("STORAGE_BUCKET", "psodo")

# How often to run backups (seconds)
BACKUP_INTERVAL = 60 * 60 * 24  # 1 hour by default (60 * 60 for one hour, 60 for one minute, 60 * 60 * 24 for one day)
ROTATE_KEEP = 7  # keep last 7 backups

# Only create MinIO client if S3_ENDPOINT is set (local development)
if S3_ENDPOINT:
    try:
        minio_client = Minio(
            endpoint=S3_ENDPOINT,
            access_key=AWS_ACCESS_KEY_ID,
            secret_key=AWS_SECRET_ACCESS_KEY,
            secure=MINIO_SECURE,
        )
        logger.info(f"[BACKUP] MinIO client initialized for {S3_ENDPOINT}")
    except Exception as e:
        logger.error(f"[BACKUP] Failed to initialize MinIO client: {e}")
        minio_client = None
else:
    logger.info("[BACKUP] S3_ENDPOINT not set, MinIO backups disabled (cloud mode)")
    minio_client = None

# -----------------------------------
# MinIO bucket polling
# -----------------------------------
async def check_minio_bucket(bucket_name: str, timeout: int = 60):
    """Poll MinIO until the bucket exists. Raises TimeoutError if not found."""
    logger.info(f"[MINIO] Waiting for bucket '{bucket_name}' to exist...")
    start_time = datetime.utcnow()
    while True:
        try:
            if minio_client.bucket_exists(bucket_name):
                logger.info(f"[MINIO] Bucket '{bucket_name}' found.")
                return
        except Exception as e:
            logger.warning(f"[MINIO] Error checking bucket: {e}")

        # Check timeout
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        if elapsed > timeout:
            raise TimeoutError(f"Bucket '{bucket_name}' did not appear within {timeout} seconds.")

        await asyncio.sleep(2)  # poll every 2 seconds

# -----------------------------------
# Backup tasks
# -----------------------------------
async def periodic_backup(cancel_event: asyncio.Event):
    while not cancel_event.is_set():
        try:
            logger.info("Starting full backup routine")
            await backup_postgres()
            await backup_minio()
            rotate_old_backups()
            logger.info("Backup routine completed")
        except Exception as e:
            logger.error(f"Unexpected error during backup: {str(e)}")
        await asyncio.sleep(BACKUP_INTERVAL)


async def backup_postgres():
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    db_backup_dir = os.path.join(BACKUP_DIR, "db")
    os.makedirs(db_backup_dir, exist_ok=True)
    backup_file = os.path.join(db_backup_dir, f"postgres_backup_{timestamp}.sql")

    logger.info(f"Starting full PostgreSQL backup to {backup_file}")

    # Construct pg_dump command
    command = [
        "pg_dump",
        "-h", POSTGRES_HOST,
        "-U", POSTGRES_USER,
        "-d", POSTGRES_DB,
        "-F", "p",  # plain SQL format
    ]

    # Set password environment variable so pg_dump doesn’t prompt for it
    env = os.environ.copy()
    env["PGPASSWORD"] = POSTGRES_PASSWORD

    # Run pg_dump
    try:
        with open(backup_file, "w", encoding="utf-8") as f:
            subprocess.run(command, stdout=f, stderr=subprocess.PIPE, check=True, env=env)
        logger.info(f"PostgreSQL backup completed successfully: {backup_file}")
    except subprocess.CalledProcessError as e:
        logger.error(f"PostgreSQL backup failed: {e.stderr.decode().strip()}")
    except Exception as e:
        logger.error(f"Unexpected error during PostgreSQL backup: {e}")

async def backup_minio():
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    minio_backup_dir = os.path.join(BACKUP_DIR, "minio", f"minio_backup_{timestamp}")
    os.makedirs(minio_backup_dir, exist_ok=True)
    
    logger.info(f"Starting MinIO backup to {minio_backup_dir}")
    
    # List all objects in the bucket
    objects = minio_client.list_objects(MINIO_BUCKET, recursive=True)
    for obj in objects:
        local_path = os.path.join(minio_backup_dir, obj.object_name)
        os.makedirs(os.path.dirname(local_path), exist_ok=True)
        minio_client.fget_object(MINIO_BUCKET, obj.object_name, local_path)
    
    logger.info(f"MinIO backup completed: {minio_backup_dir}")


def rotate_old_backups():
    """Keep only the last ROTATE_KEEP backups for both Postgres and MinIO"""
    for subdir in ["db", "minio"]:
        folder = os.path.join(BACKUP_DIR, subdir)
        if not os.path.exists(folder):
            continue
        items = sorted(
            [os.path.join(folder, d) for d in os.listdir(folder)],
            key=os.path.getmtime,
            reverse=True
        )
        for old in items[ROTATE_KEEP:]:
            if os.path.isfile(old):
                os.remove(old)
            else:
                import shutil
                shutil.rmtree(old)
            logger.info(f"Deleted old backup: {old}")
