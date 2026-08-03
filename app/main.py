"""FastAPI entrypoint for markitapp."""

import os
import uuid
from typing import Optional

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel

from . import __version__
from .config import get_settings
from .converter import convert_to_markdown
from .s3 import upload_markdown

app = FastAPI(
    title="markitapp",
    version=__version__,
    description="Convert any markitdown-supported file to Markdown and store it on S3.",
)


class ConvertResponse(BaseModel):
    url: str
    key: str
    title: Optional[str] = None
    source_filename: str


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "version": __version__}


@app.post("/convert", response_model=ConvertResponse)
async def convert(file: UploadFile = File(...)) -> ConvertResponse:
    settings = get_settings()

    if not file.filename:
        raise HTTPException(status_code=400, detail="A filename is required.")

    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(data) > settings.max_upload_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds max size of {settings.max_upload_bytes} bytes.",
        )

    base, ext = os.path.splitext(file.filename)
    ext = ext or None

    # 1. Convert to markdown
    try:
        result = convert_to_markdown(
            data,
            filename=file.filename,
            extension=ext,
            mimetype=file.content_type,
        )
    except Exception as exc:  # markitdown raises for unsupported/undetectable types
        raise HTTPException(
            status_code=422,
            detail=f"Could not convert file to markdown: {exc}",
        )

    # 2. Build a unique key and upload to S3
    safe_base = os.path.basename(base) or "document"
    key_parts = [p for p in (settings.s3_prefix.strip("/"), f"{safe_base}-{uuid.uuid4().hex}.md") if p]
    key = "/".join(key_parts)

    try:
        url = upload_markdown(key, result.markdown)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Failed to upload to S3: {exc}")

    return ConvertResponse(
        url=url,
        key=key,
        title=result.title,
        source_filename=file.filename,
    )
