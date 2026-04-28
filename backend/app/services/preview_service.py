import os
import subprocess
import asyncio
from typing import Optional

# Resolve absolute paths based on backend directory
BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def _resolve_path(path: str) -> str:
    """Convert relative path to absolute path."""
    if os.path.isabs(path):
        return path
    return os.path.join(BACKEND_DIR, path)


def convert_to_pdf(file_path: str) -> Optional[str]:
    """Convert PPT/Word to PDF using LibreOffice."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext not in [".ppt", ".pptx", ".doc", ".docx"]:
        return None

    abs_file_path = _resolve_path(file_path)
    preview_dir = os.path.join(BACKEND_DIR, "uploads", "previews")
    os.makedirs(preview_dir, exist_ok=True)

    try:
        result = subprocess.run(
            ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", preview_dir, abs_file_path],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if result.returncode != 0:
            return None

        preview_name = os.path.splitext(os.path.basename(abs_file_path))[0] + ".pdf"
        preview_path = os.path.join(preview_dir, preview_name)
        if os.path.exists(preview_path):
            # Return path relative to backend dir (consistent with material.file_path storage)
            return os.path.relpath(preview_path, BACKEND_DIR)
        return None
    except (subprocess.TimeoutExpired, FileNotFoundError):
        return None


async def convert_to_pdf_async(file_path: str) -> Optional[str]:
    """Async wrapper for LibreOffice conversion."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, convert_to_pdf, file_path)
