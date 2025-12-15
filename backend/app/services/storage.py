"""Object storage service (S3/GCS)."""
from abc import ABC, abstractmethod
from typing import BinaryIO, Optional
import boto3
from google.cloud import storage as gcs_storage
from app.config import settings
import logging

logger = logging.getLogger(__name__)


class StorageServiceInterface(ABC):
    """Interface for object storage services."""
    
    @abstractmethod
    async def upload_file(self, file_obj: BinaryIO, key: str, content_type: str) -> str:
        """Upload file and return storage URL."""
        pass
    
    @abstractmethod
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Get signed URL for file access."""
        pass
    
    @abstractmethod
    async def delete_file(self, key: str) -> bool:
        """Delete file from storage."""
        pass


class S3StorageService(StorageServiceInterface):
    """AWS S3 storage service."""
    
    def __init__(self):
        """Initialize S3 client."""
        self.s3_client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION,
        )
        self.bucket = settings.AWS_S3_BUCKET
        if not self.bucket:
            raise ValueError("AWS_S3_BUCKET not configured")
    
    async def upload_file(self, file_obj: BinaryIO, key: str, content_type: str) -> str:
        """Upload file to S3."""
        self.s3_client.upload_fileobj(
            file_obj,
            self.bucket,
            key,
            ExtraArgs={"ContentType": content_type},
        )
        return f"s3://{self.bucket}/{key}"
    
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate presigned URL."""
        return self.s3_client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )
    
    async def delete_file(self, key: str) -> bool:
        """Delete file from S3."""
        try:
            self.s3_client.delete_object(Bucket=self.bucket, Key=key)
            return True
        except Exception as e:
            logger.error(f"Failed to delete file {key}: {e}")
            return False


class GCSStorageService(StorageServiceInterface):
    """Google Cloud Storage service."""
    
    def __init__(self):
        """Initialize GCS client."""
        if settings.GCS_CREDENTIALS_PATH:
            self.client = gcs_storage.Client.from_service_account_json(settings.GCS_CREDENTIALS_PATH)
        else:
            self.client = gcs_storage.Client()
        self.bucket = self.client.bucket(settings.GCS_BUCKET)
        if not settings.GCS_BUCKET:
            raise ValueError("GCS_BUCKET not configured")
    
    async def upload_file(self, file_obj: BinaryIO, key: str, content_type: str) -> str:
        """Upload file to GCS."""
        blob = self.bucket.blob(key)
        blob.upload_from_file(file_obj, content_type=content_type)
        return f"gs://{settings.GCS_BUCKET}/{key}"
    
    async def get_file_url(self, key: str, expires_in: int = 3600) -> str:
        """Generate signed URL."""
        blob = self.bucket.blob(key)
        return blob.generate_signed_url(expiration=expires_in)
    
    async def delete_file(self, key: str) -> bool:
        """Delete file from GCS."""
        try:
            blob = self.bucket.blob(key)
            blob.delete()
            return True
        except Exception as e:
            logger.error(f"Failed to delete file {key}: {e}")
            return False


def get_storage_service() -> StorageServiceInterface:
    """Factory function to get appropriate storage service."""
    if settings.STORAGE_PROVIDER == "s3":
        return S3StorageService()
    elif settings.STORAGE_PROVIDER == "gcs":
        return GCSStorageService()
    else:
        raise ValueError(f"Unsupported storage provider: {settings.STORAGE_PROVIDER}")

