# app/services/storage_browser_service.py

import boto3 
from datetime import datetime, timezone
import json
import os
from app.storage.aws_storage_provider import AWSStorageProvider
from sqlalchemy.orm import Session
from app.models.input import Input

ROLE_ARN = "arn:aws:iam::732108543213:role/StorageBrowserUserRole"
REGION = "ap-southeast-2"

def get_storage_browser_credentials(user_id: str, organisation_id: str):
    sts = boto3.client("sts", region_name=REGION)
    prefix = f"org_{organisation_id}/user_{user_id}/"
    bucket = os.getenv("STORAGE_BUCKET")

    policy = {
        "Version": "2012-10-17",
        "Statement": [
            {
                "Sid": "ListOwnFolder",
                "Effect": "Allow",
                "Action": "s3:ListBucket",
                "Resource": f"arn:aws:s3:::{bucket}",
                "Condition": {
                    "StringLike": {
                        "s3:prefix": [
                            prefix,
                            f"{prefix}*"
                        ]
                    }
                }
            },
            {
                "Sid": "ManageOwnObjects",
                "Effect": "Allow",
                "Action": [
                    "s3:GetObject",
                    "s3:PutObject",
                    "s3:DeleteObject"
                ],
                "Resource": [
                    f"arn:aws:s3:::{bucket}/{prefix}*"
                ]
            }
        ]
    }

    response = sts.assume_role(
        RoleArn=ROLE_ARN,
        RoleSessionName=f"storage-browser-{user_id}",
        DurationSeconds=900,
        Policy=json.dumps(policy),
    )

    creds = response["Credentials"]

    return {
        "accessKeyId": creds["AccessKeyId"],
        "secretAccessKey": creds["SecretAccessKey"],
        "sessionToken": creds["SessionToken"],
        "expiration": creds["Expiration"].astimezone(timezone.utc).isoformat(),
    }

def list_storage_files(
    db: Session,
    organisation_id: str,
    user_id: str,
):
    storage = AWSStorageProvider()

    prefix = f"org_{organisation_id}/user_{user_id}/"

    response = storage.client.list_objects_v2(
        Bucket=storage.bucket,
        Prefix=prefix
        
    )

    imported_paths = {
        row.filepath
        for row in db.query(Input.filepath).all()
    }

    files = []

    for obj in response.get("Contents", []):

        key = obj["Key"]

        # Skip folder placeholders
        if key.endswith("/"):
            continue

        full_path = f"{storage.bucket}/{key}"

        files.append(
            {
                "key": key,
                "filename": key.split("/")[-1],
                "size": obj["Size"],
                "lastModified": obj["LastModified"].isoformat(),
                "imported": full_path in imported_paths,
            }
        )

    return files

