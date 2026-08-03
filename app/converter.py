"""Wrapper around the microsoft/markitdown library."""

import io
from dataclasses import dataclass
from typing import Optional

from markitdown import MarkItDown, StreamInfo

# A single reusable instance. MarkItDown is stateless for stream conversion.
_md = MarkItDown()


@dataclass
class ConversionResult:
    markdown: str
    title: Optional[str]


def convert_to_markdown(
    data: bytes,
    *,
    filename: Optional[str] = None,
    extension: Optional[str] = None,
    mimetype: Optional[str] = None,
) -> ConversionResult:
    """Convert raw file bytes into Markdown using markitdown.

    Any hints (filename, extension, mimetype) help markitdown pick the right
    converter; it also sniffs the stream content as a fallback.
    """
    stream = io.BytesIO(data)
    stream_info = StreamInfo(
        filename=filename,
        extension=extension,
        mimetype=mimetype,
    )
    result = _md.convert_stream(stream, stream_info=stream_info)
    return ConversionResult(markdown=result.markdown, title=result.title)
