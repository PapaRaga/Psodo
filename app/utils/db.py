# app/utils/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from dotenv import load_dotenv
from fastapi import Depends
import os
import json
import boto3

def get_db_url() -> str:
    # In local dev, skip Secrets Manager and use DATABASE_URL directly
    environment = os.getenv("ENVIRONMENT", "production").lower()
    is_local_dev = environment in ("local", "development", "dev")
    
    if is_local_dev:
        db_url = os.getenv("DATABASE_URL")
        if not db_url:
            raise RuntimeError("DATABASE_URL env var required for local development")
        return db_url
    
    # In production, try Secrets Manager first, then fall back to env var
    secret_name = "psodo-db-secrets"
    region_name = "ap-southeast-2"

    try:
        client = boto3.session.Session().client(
            service_name='secretsmanager',
            region_name=region_name
        )
        response = client.get_secret_value(SecretId=secret_name)
        secret_dict = json.loads(response['SecretString'])  # use json.loads, not eval()
        return (
            f"postgresql://{secret_dict['username']}:{secret_dict['password']}"
            f"@{secret_dict['host']}:{secret_dict['port']}/{secret_dict['dbname']}?sslmode=require"
        )
    except Exception as e:
        print(f"Warning: Could not retrieve secret from Secrets Manager: {e}")

    # Fallback to environment variable
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("No database URL available from Secrets Manager or DATABASE_URL env var")
    return db_url


DATABASE_URL = get_db_url()
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


# Dependency for FastAPI routes
def get_db():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()