"""Supabase Storage через REST (httpx): подписанные ссылки для прямой загрузки из браузера."""
import re
from datetime import datetime
from urllib.parse import quote

import httpx

from app.config import settings

ALLOWED_PREFIXES = ("image/", "video/")


class StorageError(Exception):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message)
        self.status = status


def _headers() -> dict:
    key = settings.supabase_service_role_key
    return {"Authorization": f"Bearer {key}", "apikey": key}


def _safe_name(name: str) -> str:
    stem, dot, ext = (name or "file").rpartition(".")
    if not dot:
        stem, ext = ext, ""
    stem = re.sub(r"[^A-Za-z0-9_-]+", "_", stem).strip("_")[:60] or "file"
    ext = re.sub(r"[^A-Za-z0-9]+", "", ext)[:8]
    return f"{stem}.{ext}" if ext else stem


def public_url(path: str) -> str:
    return f"{settings.supabase_base}/storage/v1/object/public/{settings.supabase_bucket}/{quote(path)}"


def is_own_public_url(url: str, user_id: str) -> bool:
    """Принимаем только файлы нашего бакета в папке этого пользователя."""
    if not settings.storage_enabled or not url:
        return False
    prefix = f"{settings.supabase_base}/storage/v1/object/public/{settings.supabase_bucket}/{quote(user_id)}/"
    return url.startswith(prefix) and ".." not in url


def create_signed_upload(user_id: str, filename: str, content_type: str, size: int) -> dict:
    if not settings.storage_enabled:
        raise StorageError("Хранилище не настроено", 501)
    if not content_type.startswith(ALLOWED_PREFIXES):
        raise StorageError("Можно загружать только фото, GIF и видео")
    limit = settings.max_upload_mb * 1024 * 1024
    if size <= 0 or size > limit:
        raise StorageError(f"Файл больше {settings.max_upload_mb} МБ")

    path = f"{user_id}/{int(datetime.now().timestamp() * 1000)}-{_safe_name(filename)}"
    response = httpx.post(
        f"{settings.supabase_base}/storage/v1/object/upload/sign/{settings.supabase_bucket}/{quote(path)}",
        headers=_headers(),
        timeout=15.0,
    )
    if not response.is_success:
        raise StorageError("Не удалось подготовить загрузку", 502)
    token = response.json().get("token")
    if not token:
        # старые версии API отдают url с token в query
        url = response.json().get("url", "")
        token = url.split("token=")[-1] if "token=" in url else None
    if not token:
        raise StorageError("Хранилище не вернуло токен загрузки", 502)
    return {"path": path, "token": token, "bucket": settings.supabase_bucket, "publicUrl": public_url(path)}


def upload_bytes(path: str, data: bytes, content_type: str) -> str:
    """Серверная загрузка небольших файлов (кадры анимации)."""
    response = httpx.post(
        f"{settings.supabase_base}/storage/v1/object/{settings.supabase_bucket}/{quote(path)}",
        headers={**_headers(), "Content-Type": content_type, "x-upsert": "true"},
        content=data,
        timeout=30.0,
    )
    if not response.is_success:
        raise StorageError("Не удалось сохранить файл", 502)
    return public_url(path)
