import os
import io
import boto3

from uuid import UUID
from botocore.exceptions import ClientError

from app.storage.storage_provider import StorageProvider
from app.storage.storage_paths import build_path, FILE_CONFIG


class S3StorageProvider(StorageProvider):

    def __init__(self):
        self.bucket = os.getenv("STORAGE_BUCKET")
        self.region = os.getenv("S3_REGION", "ap-southeast-2")
        
        endpoint_url = os.getenv("S3_ENDPOINT")  # only set for local MinIO/LocalStack

        if endpoint_url:
            # Local dev — use keys from .env (MinIO)
            self.client = boto3.client(
                "s3",
                endpoint_url=endpoint_url,
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
                region_name=self.region
            )
        else:
            # Production — credentials come from the ECS task IAM role automatically
            self.client = boto3.client(
                "s3",
                region_name=self.region
            )

    def ensure_bucket(self):
        """Ensure the bucket exists."""

        try:
            self.client.head_bucket(Bucket=self.bucket)

        except ClientError as e:

            error_code = e.response["Error"]["Code"]

            if error_code in ["404", "NoSuchBucket"]:

                # AWS requires region configuration outside us-east-1
                if self.region == "us-east-1":
                    self.client.create_bucket(Bucket=self.bucket)
                else:
                    self.client.create_bucket(
                        Bucket=self.bucket,
                        CreateBucketConfiguration={
                            "LocationConstraint": self.region
                        }
                    )
            else:
                raise


    def health_check(self):
        """Confirm storage connectivity."""

        self.client.list_objects_v2(
            Bucket=self.bucket,
            MaxKeys=1
        )


    def _parse_filepath(self, filepath: str):

        parts = filepath.split("/", 1)

        if len(parts) != 2:
            raise ValueError("Invalid filepath format")

        return parts[1]


    def upload_file(
        self,
        org_id: UUID,
        user_id: UUID,
        file_type: str,
        filename: str,
        category: str,
        local_path: str | None = None,
        file_buffer: io.BytesIO | None = None
    ) -> str:

        cfg = FILE_CONFIG[file_type]

        if not filename.endswith(cfg["ext"]):
            filename += cfg["ext"]

        object_name = build_path(
            org_id,
            user_id,
            file_type,
            category,
            filename
        )

        if local_path:

            self.client.upload_file(
                local_path,
                self.bucket,
                object_name
            )

        elif file_buffer:

            self.client.upload_fileobj(
                file_buffer,
                self.bucket,
                object_name
            )

        else:
            raise ValueError("Need local_path or file_buffer")

        return f"{self.bucket}/{object_name}"
    
    def download_file(self, bucket: str, key: str) -> bytes:
        
        response = self.client.get_object(
            Bucket=bucket,
            Key=key,
        )

        return response["Body"].read()


    def retrieve_file(self, filepath: str):

        object_name = self._parse_filepath(filepath)

        return self.client.get_object(
            Bucket=self.bucket,
            Key=object_name
        )["Body"]


    def rename_file(
        self,
        old_filepath: str,
        new_filename: str,
        file_type: str,
        org_id: UUID,
        user_id: UUID,
        category: str
    ) -> str:

        cfg = FILE_CONFIG[file_type]

        if not new_filename.endswith(cfg["ext"]):
            new_filename += cfg["ext"]

        new_path = build_path(
            org_id,
            user_id,
            file_type,
            category,
            new_filename
        )

        old_object = self._parse_filepath(old_filepath)

        self.client.copy_object(
            Bucket=self.bucket,
            CopySource=f"{self.bucket}/{old_object}",
            Key=new_path
        )

        self.client.delete_object(
            Bucket=self.bucket,
            Key=old_object
        )

        return f"{self.bucket}/{new_path}"

    # not currently used
    def delete_file(self, filepath: str):

        object_name = self._parse_filepath(filepath)

        self.client.delete_object(
            Bucket=self.bucket,
            Key=object_name
        )

    def replace_file(
        self, 
        org_id: UUID,
        user_id: UUID,
        file_type: str,
        filename: str,
        category: str,
        local_path: str | None = None,
        file_buffer: io.BytesIO | None = None
    ) -> str:

        cfg = FILE_CONFIG[file_type]

        if not filename.endswith(cfg["ext"]):
            filename += cfg["ext"]

        object_name = build_path(
            org_id,
            user_id,
            file_type,
            category,
            filename
        )

        if local_path:
            self.client.upload_file(
                local_path,
                self.bucket,
                object_name
            )

        elif file_buffer:
            self.client.upload_fileobj(
                file_buffer,
                self.bucket,
                object_name
            )

        else:
            raise ValueError("Need local_path or file_buffer")

        return f"{self.bucket}/{object_name}"