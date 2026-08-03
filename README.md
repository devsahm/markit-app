# markitapp

A small FastAPI service that converts any file supported by
[microsoft/markitdown](https://github.com/microsoft/markitdown) into Markdown,
uploads the result to S3, and returns the full URL of the generated `.md` file.

Supported inputs include PDF, Word, PowerPoint, Excel, images (OCR), audio
(transcription), HTML, CSV/JSON/XML, ZIP archives, EPUB, and more — markitdown
picks the right converter from the filename, content type, and file contents.

## Setup

```bash
cd markitapp
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env   # then fill in your AWS credentials + bucket
```

## Run

```bash
uvicorn app.main:app --reload
```

Interactive docs: http://127.0.0.1:8000/docs

## Usage

```bash
curl -X POST http://127.0.0.1:8000/convert \
  -F "file=@/path/to/report.pdf"
```

Response:

```json
{
  "url": "https://your-bucket.s3.us-east-1.amazonaws.com/markdown/report-3f2a....md",
  "key": "markdown/report-3f2a....md",
  "title": "Report",
  "source_filename": "report.pdf"
}
```

## Configuration

All settings come from environment variables / `.env` (see `.env.example`):

| Variable | Description |
| --- | --- |
| `S3_BUCKET` | Target bucket (required) |
| `AWS_REGION` | AWS region (default `us-east-1`) |
| `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` | Credentials (optional if using an instance role) |
| `S3_PREFIX` | Key prefix / folder (default `markdown`) |
| `S3_PUBLIC` | `true` returns a plain URL; `false` returns a presigned URL |
| `PRESIGN_EXPIRY` | Presigned URL lifetime in seconds (default `3600`) |
| `S3_ENDPOINT_URL` | For S3-compatible providers (MinIO, Spaces, R2) |
| `PUBLIC_BASE_URL` | Optional CDN / custom domain for public URLs |
| `MAX_UPLOAD_BYTES` | Max upload size (default 50 MB) |

## Notes

- If `S3_PUBLIC=true`, make sure your bucket policy / object ACL actually
  allows public reads, otherwise use `S3_PUBLIC=false` to get presigned URLs.
- markitdown's `[all]` extra pulls in optional dependencies (PDF, docx, audio,
  etc.). Trim `requirements.txt` if you only need a subset.
