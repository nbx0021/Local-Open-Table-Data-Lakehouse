import os
from minio import Minio
from minio.error import S3Error
from src.utils.logger import get_logger

logger = get_logger(__name__)

class MinioHandler:
    def __init__(self):
        self.endpoint = os.environ.get("MINIO_ENDPOINT", "localhost:9000")
        self.access_key = os.environ.get("MINIO_ACCESS_KEY", "admin")
        self.secret_key = os.environ.get("MINIO_SECRET_KEY", "password123")
        self.secure = os.environ.get("MINIO_SECURE", "false").lower() == "true"
        
        self.client = Minio(
            self.endpoint,
            access_key=self.access_key,
            secret_key=self.secret_key,
            secure=self.secure
        )

    def ensure_bucket(self, bucket_name: str) -> bool:
        """Ensures that a bucket exists, creates it if not."""
        try:
            if not self.client.bucket_exists(bucket_name):
                self.client.make_bucket(bucket_name)
                logger.info(f"Created bucket '{bucket_name}'")
            else:
                logger.debug(f"Bucket '{bucket_name}' already exists")
            return True
        except S3Error as e:
            logger.error(f"Error checking/creating bucket {bucket_name}: {e}")
            return False
            
    def upload_file(self, bucket_name: str, object_name: str, file_path: str) -> bool:
        """Uploads a file to MinIO."""
        try:
            self.client.fput_object(bucket_name, object_name, file_path)
            logger.debug(f"Uploaded {file_path} to {bucket_name}/{object_name}")
            return True
        except S3Error as e:
            logger.error(f"Error uploading file {file_path}: {e}")
            return False
