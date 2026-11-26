import os
from app.storage.S3_storage_provider import S3StorageProvider
from app.storage.storage_provider import StorageProvider

def get_storage() -> StorageProvider:

    provider = os.getenv("STORAGE_PROVIDER", "s3")

    if provider == "s3":
        return S3StorageProvider()

    raise ValueError("Unknown storage provider")