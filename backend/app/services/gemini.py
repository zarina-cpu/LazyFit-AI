"""Gemini только через лёгкий SDK google-genai: без opencv/moviepy/torch (лимит 512 МБ на Render)."""
import os
import tempfile
import time

import httpx

from app.config import settings
from app.services.storage import StorageError, upload_bytes
from app.services.visual_media import build_image_generation_requests

TEXT_MODELS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]
IMAGE_MODELS = [
    "gemini-3.1-flash-lite-image",
    "gemini-3.1-flash-image",
    "gemini-2.5-flash-image",
]
MAX_ANALYZE_BYTES = 100 * 1024 * 1024
_client = None


def _get_client():
    global _client
    if not settings.gemini_api_key:
        return None
    if _client is None:
        from google import genai

        _client = genai.Client(api_key=settings.gemini_api_key)
    return _client


def generate_text(prompt: str, temperature: float = 0.7, parts: list | None = None) -> str | None:
    client = _get_client()
    if client is None:
        return None
    from google.genai import types

    contents = [*(parts or []), prompt]
    last_error = None
    for model in TEXT_MODELS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(
                    temperature=temperature,
                    http_options=types.HttpOptions(timeout=60000),
                ),
            )
            if response.text:
                return response.text
        except Exception as error:  # SDK кидает разные ошибки: пробуем следующую модель
            last_error = str(error)
    print("Gemini unavailable:", last_error)
    return None


def analyze_media(public_url: str, mime_type: str, prompt: str) -> str | None:
    """Видео/картинка из Supabase → Files API Gemini → текст. Файл стримится на диск, не в RAM."""
    client = _get_client()
    if client is None:
        return None
    tmp_path = None
    uploaded = None
    try:
        suffix = os.path.splitext(public_url.split("?")[0])[1] or ""
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            total = 0
            with httpx.stream("GET", public_url, timeout=60.0, follow_redirects=True) as response:
                response.raise_for_status()
                for chunk in response.iter_bytes(1024 * 1024):
                    total += len(chunk)
                    if total > MAX_ANALYZE_BYTES:
                        return None
                    tmp.write(chunk)
        uploaded = client.files.upload(file=tmp_path, config={"mime_type": mime_type})
        deadline = time.time() + 60
        while getattr(uploaded.state, "name", str(uploaded.state)) == "PROCESSING" and time.time() < deadline:
            time.sleep(2)
            uploaded = client.files.get(name=uploaded.name)
        if getattr(uploaded.state, "name", str(uploaded.state)) != "ACTIVE":
            return None
        return generate_text(prompt, temperature=0.35, parts=[uploaded])
    except Exception as error:
        print("Gemini media analysis failed:", error)
        return None
    finally:
        if uploaded is not None:
            try:
                client.files.delete(name=uploaded.name)
            except Exception:
                pass
        if tmp_path and os.path.exists(tmp_path):
            os.remove(tmp_path)


def generate_demo_frames(exercise_id: str, visual: dict) -> dict | None:
    """Два кадра анимации (a/b) через Gemini image → Supabase Storage. Возвращает {'a': url, 'b': url}."""
    client = _get_client()
    if client is None or not settings.storage_enabled:
        return None
    requests = [r for r in build_image_generation_requests(visual) if r["slot"] in ("a", "b")]
    if len(requests) < 2:
        return None
    from google.genai import types

    urls = {}
    for item in requests:
        data = None
        for model in IMAGE_MODELS:
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=item["prompt"],
                    config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
                )
                for part in response.candidates[0].content.parts:
                    if getattr(part, "inline_data", None) and part.inline_data.data:
                        data = part.inline_data.data
                        break
                if data:
                    break
            except Exception as error:
                print(f"Gemini image {model} failed:", error)
        if not data:
            return None
        try:
            urls[item["slot"]] = upload_bytes(f"demos/{exercise_id}-{item['slot']}.png", data, "image/png")
        except StorageError as error:
            print("Demo frame upload failed:", error)
            return None
    return urls
