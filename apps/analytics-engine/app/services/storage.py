"""R2 Storage Service - Download and upload files from Cloudflare R2"""

import io
from pathlib import Path
from typing import Optional
import boto3
from botocore.config import Config

from app.core.config import settings


class StorageService:
    """Service for interacting with Cloudflare R2 storage (S3-compatible)"""

    _client = None

    @classmethod
    def get_client(cls):
        """Get or create the S3 client for R2"""
        if cls._client is None:
            if not settings.r2_account_id or not settings.r2_access_key_id:
                raise ValueError("R2 credentials not configured")

            cls._client = boto3.client(
                "s3",
                endpoint_url=f"https://{settings.r2_account_id}.r2.cloudflarestorage.com",
                aws_access_key_id=settings.r2_access_key_id,
                aws_secret_access_key=settings.r2_secret_access_key,
                config=Config(
                    signature_version="s3v4",
                    s3={"addressing_style": "path"},
                ),
                region_name="auto",
            )
        return cls._client

    @classmethod
    def download_file(cls, storage_path: str, local_path: Optional[Path] = None) -> bytes:
        """
        Download a file from R2.

        Args:
            storage_path: The path in R2 (e.g., "projects/abc/sources/xyz/file.xlsx")
            local_path: Optional local path to save the file to

        Returns:
            The file contents as bytes
        """
        client = cls.get_client()
        bucket = settings.r2_bucket_name

        response = client.get_object(Bucket=bucket, Key=storage_path)
        content = response["Body"].read()

        if local_path:
            local_path.parent.mkdir(parents=True, exist_ok=True)
            local_path.write_bytes(content)

        return content

    @classmethod
    def upload_file(cls, storage_path: str, content: bytes, content_type: str = "application/octet-stream") -> str:
        """
        Upload a file to R2.

        Args:
            storage_path: The path in R2
            content: The file contents
            content_type: MIME type of the file

        Returns:
            The storage path
        """
        client = cls.get_client()
        bucket = settings.r2_bucket_name

        client.put_object(
            Bucket=bucket,
            Key=storage_path,
            Body=content,
            ContentType=content_type,
        )

        return storage_path

    @classmethod
    def upload_dataframe_as_parquet(cls, storage_path: str, df) -> str:
        """
        Upload a pandas DataFrame as a Parquet file to R2.

        Args:
            storage_path: The path in R2 (should end with .parquet)
            df: The pandas DataFrame

        Returns:
            The storage path
        """
        import pandas as pd

        buffer = io.BytesIO()
        df.to_parquet(buffer, index=False)
        buffer.seek(0)

        return cls.upload_file(
            storage_path,
            buffer.read(),
            content_type="application/octet-stream"
        )

    @classmethod
    def get_public_url(cls, storage_path: str) -> str:
        """Get a public URL for a file (requires public bucket or custom domain)"""
        return f"https://{settings.r2_bucket_name}.{settings.r2_account_id}.r2.cloudflarestorage.com/{storage_path}"

    @classmethod
    def file_exists(cls, storage_path: str) -> bool:
        """Check if a file exists in R2"""
        try:
            client = cls.get_client()
            client.head_object(Bucket=settings.r2_bucket_name, Key=storage_path)
            return True
        except client.exceptions.ClientError:
            return False


# Convenience functions
def download_file(storage_path: str, local_path: Optional[Path] = None) -> bytes:
    return StorageService.download_file(storage_path, local_path)

def upload_file(storage_path: str, content: bytes, content_type: str = "application/octet-stream") -> str:
    return StorageService.upload_file(storage_path, content, content_type)

def upload_dataframe_as_parquet(storage_path: str, df) -> str:
    return StorageService.upload_dataframe_as_parquet(storage_path, df)
