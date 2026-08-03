"""Application configuration loaded from environment variables / .env file."""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # --- App ---
    app_name: str = "markitapp"
    max_upload_bytes: int = 50 * 1024 * 1024  # 50 MB

    # --- AWS / S3 ---
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"
    s3_bucket: str
    # Optional prefix (folder) under which markdown files are stored.
    s3_prefix: str = "markdown"
    # For S3-compatible providers (MinIO, DigitalOcean Spaces, R2). Leave unset for AWS.
    s3_endpoint_url: Optional[str] = None
    # If your bucket/objects are public, the returned URL is directly reachable.
    # Otherwise a presigned URL is returned instead.
    s3_public: bool = True
    # Lifetime (seconds) of presigned URLs when s3_public is False.
    presign_expiry: int = 3600
    # Optional CDN / custom domain to build public URLs from (no trailing slash),
    # e.g. https://cdn.example.com
    public_base_url: Optional[str] = None


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
