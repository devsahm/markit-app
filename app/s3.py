"""S3 upload helper. Works with AWS S3 and S3-compatible providers."""

from functools import lru_cache
from typing import Optional

import boto3
from botocore.config import Config as BotoConfig

from .config import get_settings


@lru_cache
def _client():
    settings = get_settings()
    return boto3.client(
        "s3",
        region_name=settings.aws_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key,
        endpoint_url=settings.s3_endpoint_url,
        config=BotoConfig(signature_version="s3v4"),
    )


def _public_url(key: str) -> str:
    settings = get_settings()
    if settings.public_base_url:
        return f"{settings.public_base_url.rstrip('/')}/{key}"
    if settings.s3_endpoint_url:
        # S3-compatible provider (MinIO / Spaces / R2)
        base = settings.s3_endpoint_url.rstrip("/")
        return f"{base}/{settings.s3_bucket}/{key}"
    # Standard AWS virtual-hosted-style URL
    return f"https://{settings.s3_bucket}.s3.{settings.aws_region}.amazonaws.com/{key}"


def upload_markdown(key: str, markdown: str) -> str:
    """Upload markdown text to S3 under `key` and return a reachable URL.

    Returns a plain public URL when `s3_public` is true, otherwise a
    time-limited presigned URL.
    """
    settings = get_settings()
    client = _client()

    body = markdown.encode("utf-8")
    put_kwargs: dict = {
        "Bucket": settings.s3_bucket,
        "Key": key,
        "Body": body,
        "ContentType": "text/markdown; charset=utf-8",
    }
    client.put_object(**put_kwargs)

    if settings.s3_public:
        return _public_url(key)

    return client.generate_presigned_url(
        "get_object",
        Params={"Bucket": settings.s3_bucket, "Key": key},
        ExpiresIn=settings.presign_expiry,
    )
