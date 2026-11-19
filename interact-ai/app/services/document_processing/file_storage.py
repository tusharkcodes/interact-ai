"""Local file storage for uploaded knowledge-base documents."""

from __future__ import annotations

import re
from pathlib import Path
from uuid import UUID

from app.core.config import settings


_UNSAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]+")


def _safe_shop_dir(shop_id: str) -> str:
    return _UNSAFE_CHARS.sub("_", shop_id).strip("._") or "unknown-shop"


def _safe_filename(filename: str) -> str:
    name = Path(filename).name
    stem = _UNSAFE_CHARS.sub("_", Path(name).stem).strip("._") or "file"
    suffix = Path(name).suffix.lower()
    return f"{stem}{suffix}"


def build_storage_path(
    shop_id: str,
    document_id: UUID,
    original_filename: str,
) -> Path:
    extension = Path(original_filename).suffix.lower()
    filename = f"{document_id}{extension}"
    return (
        Path(settings.UPLOAD_DIR)
        / _safe_shop_dir(shop_id)
        / filename
    )


def save_upload_bytes(
    *,
    shop_id: str,
    document_id: UUID,
    original_filename: str,
    content: bytes,
) -> Path:
    path = build_storage_path(shop_id, document_id, original_filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    return path


def delete_storage_file(storage_path: str | None) -> None:
    if not storage_path:
        return

    path = Path(storage_path)
    if path.exists() and path.is_file():
        path.unlink()
