import os
import uuid
import shutil
from datetime import datetime
from fastapi import HTTPException, UploadFile, Request
from fastapi.responses import StreamingResponse, FileResponse
from app.config import settings

ALLOWED_TYPES = settings.ALLOWED_VIDEO_TYPES + settings.ALLOWED_DOC_TYPES


def get_file_type(filename: str) -> str:
    ext = os.path.splitext(filename)[1].lower()
    if ext in settings.ALLOWED_VIDEO_TYPES:
        return "video"
    if ext == ".pdf":
        return "pdf"
    if ext in [".ppt", ".pptx"]:
        return "ppt"
    if ext in [".doc", ".docx"]:
        return "word"
    if ext in (".jpg", ".jpeg", ".png", ".gif"):
        return "image"
    return "unknown"


def validate_file(file: UploadFile) -> None:
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in ALLOWED_TYPES:
        raise HTTPException(status_code=400, detail=f"Unsupported file type: {ext}")


async def save_file(file: UploadFile, sub_dir: str = "materials") -> tuple[str, int]:
    validate_file(file)
    os.makedirs(os.path.join(settings.UPLOAD_DIR, sub_dir), exist_ok=True)
    date_str = datetime.now().strftime("%Y%m%d")
    ext = os.path.splitext(file.filename or "")[1]
    new_name = f"{uuid.uuid4().hex}{ext}"
    file_dir = os.path.join(settings.UPLOAD_DIR, sub_dir, date_str)
    os.makedirs(file_dir, exist_ok=True)
    file_path = os.path.join(file_dir, new_name)
    file_size = 0
    with open(file_path, "wb") as buffer:
        while content := await file.read(1024 * 1024):
            buffer.write(content)
            file_size += len(content)
    return file_path, file_size


def delete_file(file_path: str) -> None:
    if file_path and os.path.exists(file_path):
        os.remove(file_path)


def serve_file(file_path: str, as_attachment: bool = True) -> FileResponse:
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(file_path, filename=os.path.basename(file_path), media_type="application/octet-stream", headers={"Content-Disposition": f'attachment; filename="{os.path.basename(file_path)}"'})


async def stream_video(request: Request, file_path: str):
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Video not found")
    file_size = os.path.getsize(file_path)
    range_header = request.headers.get("range")
    content_type = "video/mp4"
    ext = os.path.splitext(file_path)[1].lower()
    type_map = {".mp4": "video/mp4", ".webm": "video/webm", ".avi": "video/x-msvideo", ".mov": "video/quicktime", ".mkv": "video/x-matroska"}
    content_type = type_map.get(ext, "video/mp4")

    if not range_header:
        return FileResponse(file_path, media_type=content_type, headers={"Accept-Ranges": "bytes"})

    try:
        start, end = range_header.replace("bytes=", "").split("-")
        start = int(start)
        end = int(end) if end else file_size - 1
    except ValueError:
        start, end = 0, file_size - 1

    chunk_size = end - start + 1

    async def file_iterator():
        with open(file_path, "rb") as f:
            f.seek(start)
            remaining = chunk_size
            while remaining > 0:
                chunk = f.read(min(8192, remaining))
                if not chunk:
                    break
                remaining -= len(chunk)
                yield chunk

    return StreamingResponse(
        file_iterator(),
        status_code=206,
        media_type=content_type,
        headers={
            "Accept-Ranges": "bytes",
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Content-Length": str(chunk_size),
        },
    )
