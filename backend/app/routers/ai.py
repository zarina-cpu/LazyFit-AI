import re
import shutil
from datetime import datetime

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.config import settings
from app.db import SessionLocal, get_db
from app.deps import require_user
from app.http import fail, ok
from app.models import Exercise, User
from app.services.ai import chat_with_coach, parse_exercise_input
from app.services.exercises import save_parsed_exercise
from app.services.gemini import generate_demo_frames
from app.services.plan import generate_plan
from app.services.storage import is_own_public_url

router = APIRouter()


class ChatBody(BaseModel):
    message: str | None = None
    history: list | None = None


@router.post("/api/ai/chat")
def ai_chat(body: ChatBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    message = (body.message or "").strip()
    if not message:
        return fail("Напишите запрос", 400)
    return ok(chat_with_coach(message, body.history or [], user.target_goal))


@router.post("/api/ai/plan")
def ai_plan(user: User = Depends(require_user), db: Session = Depends(get_db)):
    try:
        plan = generate_plan(db, user.id, user.target_goal or "MAINTAIN")
    except ValueError as error:
        return fail(str(error), 400)
    return ok({"ok": True, "planId": plan.id})


def _generate_frames_task(exercise_id: str, visual: dict) -> None:
    """Фоновая генерация кадров анимации: свой сеанс БД, ответ пользователю уже ушёл."""
    urls = generate_demo_frames(exercise_id, visual)
    if not urls:
        return
    db = SessionLocal()
    try:
        exercise = db.get(Exercise, exercise_id)
        if exercise:
            exercise.demo_frame_a = urls.get("a")
            exercise.demo_frame_b = urls.get("b")
            db.commit()
    finally:
        db.close()


def _media_type_for(content_type: str, filename: str) -> str:
    if content_type.startswith("video"):
        return "VIDEO"
    if filename.lower().endswith(".gif") or content_type == "image/gif":
        return "GIF"
    return "IMAGE"


@router.post("/api/ai/parse")
def ai_parse(
    background: BackgroundTasks,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
    sourceUrl: str = Form(""),
    text: str = Form(""),
    mediaUrl: str = Form(""),
    mediaMime: str = Form(""),
    fileName: str = Form(""),
    file: UploadFile | None = File(None),
):
    source_url = (sourceUrl or "").strip()
    note = (text or "").strip()
    has_file = file is not None and bool(file.filename)
    media_url = (mediaUrl or "").strip() or None
    if not source_url and not note and not has_file and not media_url:
        return fail("Нужна ссылка, текст или файл", 400)

    file_name = (fileName or "").strip() or None
    media_type = "LINK" if source_url else "IMAGE"
    media_for_ai = None

    if media_url:
        # файл уже лежит в Supabase (прямая загрузка из браузера): принимаем только свой бакет и свою папку
        if not is_own_public_url(media_url, user.id):
            return fail("Недопустимая ссылка на файл", 400)
        mime = (mediaMime or "").strip() or "image/jpeg"
        media_type = _media_type_for(mime, file_name or media_url)
        media_for_ai = {"url": media_url, "mimeType": mime}
    elif has_file:
        # фолбэк для локальной разработки без Storage: пишем на диск чанками, не читая файл в память
        file_name = file.filename
        safe = re.sub(r"[^\w.\-а-яА-Я]+", "_", file.filename or "file")
        stored = f"{int(datetime.now().timestamp() * 1000)}-{safe}"
        settings.uploads_dir.mkdir(parents=True, exist_ok=True)
        with open(settings.uploads_dir / stored, "wb") as out:
            shutil.copyfileobj(file.file, out)
        media_url = f"/uploads/{stored}"
        media_type = _media_type_for(file.content_type or "", file.filename or "")

    parsed = parse_exercise_input(source_url or None, note or None, file_name, media_for_ai)
    exercise = save_parsed_exercise(
        db,
        user.id,
        parsed,
        {
            "sourceUrl": source_url or None,
            "mediaUrl": media_url,
            "mediaType": parsed.get("mediaType") or media_type,
        },
    )
    db.commit()
    if settings.gemini_api_key and settings.storage_enabled:
        background.add_task(_generate_frames_task, exercise["id"], parsed)
    return ok({"exercise": exercise})
