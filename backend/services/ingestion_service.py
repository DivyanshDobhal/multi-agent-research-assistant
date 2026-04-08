from __future__ import annotations

from pathlib import Path
import re
from uuid import uuid4

from fastapi import UploadFile
from pypdf import PdfReader

from backend.utils.text import first_nonempty_line, normalize_whitespace


class IngestionService:
    def __init__(self, uploads_dir: Path):
        self.uploads_dir = uploads_dir
        self.uploads_dir.mkdir(parents=True, exist_ok=True)

    async def save_upload(self, upload: UploadFile) -> dict:
        safe_name = self._sanitize_filename(upload.filename or f"upload-{uuid4().hex}.pdf")
        target = self.uploads_dir / safe_name
        data = await upload.read()
        target.write_bytes(data)

        extracted_text = self.extract_text(target)
        title = first_nonempty_line(extracted_text) or target.stem.replace("_", " ").title()

        if target.suffix.lower() == ".pdf":
            text_path = target.with_suffix(".txt")
            text_path.write_text(extracted_text, encoding="utf-8")
            stored_path = text_path
        else:
            stored_path = target

        return {
            "filename": upload.filename or safe_name,
            "stored_path": str(stored_path),
            "detected_title": title,
            "content": extracted_text,
        }

    def extract_text(self, path: Path) -> str:
        suffix = path.suffix.lower()
        if suffix == ".pdf":
            reader = PdfReader(str(path))
            text = "\n".join(page.extract_text() or "" for page in reader.pages)
            return normalize_whitespace(text)
        return normalize_whitespace(path.read_text(encoding="utf-8", errors="ignore"))

    def _sanitize_filename(self, value: str) -> str:
        value = value.strip().replace(" ", "_")
        value = re.sub(r"[^A-Za-z0-9._-]", "", value)
        return value or f"upload-{uuid4().hex}.pdf"
