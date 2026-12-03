import io
import uuid
from datetime import timedelta
from typing import BinaryIO
from urllib.parse import urlsplit
from minio import Minio
from minio.error import S3Error
from app.config import get_settings


class StorageService:
    def __init__(self):
        settings = get_settings()
        self.client = Minio(
            urlsplit(settings.s3_endpoint_url).netloc,
            access_key=settings.s3_access_key,
            secret_key=settings.s3_secret_key,
            secure=settings.s3_secure,
        )
        self.bucket = settings.s3_bucket_name

    def _ensure_bucket_exists(self) -> None:
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)

    def upload_file(
        self,
        file_data: bytes | BinaryIO,
        object_key: str | None = None,
        content_type: str = "application/octet-stream",
    ) -> str:
        """Upload file to MinIO. Returns the object key."""
        self._ensure_bucket_exists()
        if object_key is None:
            object_key = f"uploads/{uuid.uuid4()}"

        if isinstance(file_data, bytes):
            file_data = io.BytesIO(file_data)

        self.client.put_object(
            self.bucket,
            object_key,
            file_data,
            length=-1,
            part_size=10 * 1024 * 1024,
            content_type=content_type,
        )
        return object_key

    def download_file(self, object_key: str) -> bytes:
        """Download file from MinIO as bytes."""
        try:
            response = self.client.get_object(self.bucket, object_key)
            return response.read()
        except S3Error as e:
            if e.code == "NoSuchKey":
                raise FileNotFoundError(f"Object {object_key} not found")
            raise

    def get_presigned_url(
        self,
        object_key: str,
        expires: timedelta = timedelta(hours=1),
    ) -> str:
        """Generate a presigned URL for temporary access."""
        return self.client.presigned_get_object(self.bucket, object_key, expires=expires)

    def delete_file(self, object_key: str) -> None:
        """Delete file from MinIO."""
        self.client.remove_object(self.bucket, object_key)

    def file_exists(self, object_key: str) -> bool:
        """Check if file exists in MinIO."""
        try:
            self.client.stat_object(self.bucket, object_key)
            return True
        except S3Error:
            return False


storage_service = StorageService()