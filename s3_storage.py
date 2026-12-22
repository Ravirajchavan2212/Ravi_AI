
import boto3
import os

AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
BUCKET_NAME = os.getenv(
    "S3_BUCKET_NAME",
    "ravi-ai-cloud-storage-2026"
)

AWS_PROFILE = os.getenv("AWS_PROFILE")


def get_s3_client():
    """Create an S3 client using the available AWS credentials."""

    if AWS_PROFILE:
        session = boto3.Session(
            profile_name=AWS_PROFILE,
            region_name=AWS_REGION
        )
    else:
        session = boto3.Session(region_name=AWS_REGION)

    return session.client("s3")


def validate_object_name(object_name):
    """Allow operations only inside uploads/."""

    return (
        isinstance(object_name, str)
        and object_name.startswith("uploads/")
        and ".." not in object_name.split("/")
        and not object_name.endswith("/")
    )


def upload_file(file_path, object_name=None):
    """Upload a file to Amazon S3."""

    if not os.path.isfile(file_path):
        return False, "File does not exist."

    if object_name is None:
        object_name = f"uploads/{os.path.basename(file_path)}"

    if not validate_object_name(object_name):
        return False, "Invalid S3 object path."

    try:
        s3 = get_s3_client()
        s3.upload_file(file_path, BUCKET_NAME, object_name)

        return True, f"Uploaded successfully: {object_name}"

    except Exception as error:
        return False, str(error)


def list_files():
    """List files inside the uploads folder."""

    try:
        s3 = get_s3_client()
        paginator = s3.get_paginator("list_objects_v2")

        files = []

        for page in paginator.paginate(
            Bucket=BUCKET_NAME,
            Prefix="uploads/"
        ):
            for item in page.get("Contents", []):
                files.append(item["Key"])

        return files

    except Exception as error:
        print("S3 listing error:", error)
        return []


def download_file(object_name, download_path):
    """Download a file from Amazon S3."""

    if not validate_object_name(object_name):
        return False, "Invalid S3 object path."

    try:
        s3 = get_s3_client()
        s3.download_file(BUCKET_NAME, object_name, download_path)

        return True, f"Downloaded successfully: {download_path}"

    except Exception as error:
        return False, str(error)


def delete_file(object_name):
    """Delete a file from Amazon S3."""

    if not validate_object_name(object_name):
        return False, "Invalid S3 object path."

    try:
        s3 = get_s3_client()
        s3.delete_object(Bucket=BUCKET_NAME, Key=object_name)

        return True, f"Deleted successfully: {object_name}"

    except Exception as error:
        return False, str(error)
