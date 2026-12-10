import json
import re
from urllib.parse import urlparse

from app.config import settings
from app.services.gemini import analyze_media, generate_text
from app.services.visual_media import (
    VISUAL_COT_RULES,
    VISUAL_JSON_FIELDS,
    has_valid_visual_fields,
    merge_exercise_with_visual,
    mock_visual_scenario,
    normalize_visual_fields,
)

SYSTEM_RULES = f"""Ты — LazyFit AI, тренер для ленивых. Пиши по-русски, тепло, коротко, без токсичной мотивации.
Упражнения должны быть реалистичными: диван, ковёр, сериал, бутылка воды, без зала и сложного инвентаря.
Никогда не предлагай опасные нагрузки при боли. Если пользователь жалуется на боль — дай щадящую альтернативу и посоветуй врача при острой боли.

{VISUAL_COT_RULES}

Верни СТРОГО JSON без markdown."""

MODELS = ["gemini-3.1-flash-lite", "gemini-3.5-flash-lite"]
CATEGORY_HINTS = [
    ("лица", "Для лица"),
    ("фейс", "Для лица"),
    ("шеи", "Для шеи"),
    ("шея", "Для шеи"),
    ("спин", "Для спины"),
    ("поясниц", "Для спины"),
    ("рук", "Для рук"),
    ("трицепс", "Для рук"),
    ("бицепс", "Для рук"),
    ("плеч", "Для рук"),
    ("ног", "Для ног"),
    ("бедр", "Для ног"),
    ("ягодиц", "Для ягодиц"),
    ("таз", "Для ягодиц"),
    ("пресс", "Для пресса"),
    ("живот", "Для пресса"),
    ("кор", "Для кора"),
    ("планк", "Для кора"),
]


def extract_json(text: str | None):
    if not text:
        return None
    trimmed = text.strip()
    try:
        return json.loads(trimmed)
    except json.JSONDecodeError:
        pass
    start, end = trimmed.find("{"), trimmed.rfind("}")
    if start >= 0 and end > start:
        try:
            return json.loads(trimmed[start : end + 1])
        except json.JSONDecodeError:
            pass
    start, end = trimmed.find("["), trimmed.rfind("]")
    if start >= 0 and end > start:
        try:
            return json.loads(trimmed[start : end + 1])
        except json.JSONDecodeError:
            return None
    return None


def guess_categories(text: str | None) -> list[str]:
    value = (text or "").lower()
    found = [name for key, name in CATEGORY_HINTS if key in value]
    unique = list(dict.fromkeys(found))
    if "Для ленивых" not in unique:
        unique.append("Для ленивых")
    return unique or ["Для ленивых", "Для кора"]


def title_from_source(source_url: str | None, text: str | None) -> str:
    if text:
        first = re.split(r"[.!?]", text)[0].strip()
        if 8 < len(first) < 80:
            return first
    if source_url:
        try:
            parsed = urlparse(source_url)
            parts = [part for part in parsed.path.split("/") if part]
            slug = parts[-1] if parts else ""
            if slug:
                return re.sub(r"[-_]+", " ", slug)[:60]
            return f"Ленивое упражнение из {parsed.hostname}"
        except ValueError:
            return "Упражнение из ссылки"
    return "Ленивое упражнение с дивана"


def mock_parse(source_url: str | None, text: str | None, file_name: str | None) -> dict:
    blob = f"{text or ''} {source_url or ''} {file_name or ''}"
    if file_name and re.search(r"\.gif$", file_name, re.I):
        media_type = "GIF"
    elif file_name and re.search(r"\.(mp4|mov|webm)$", file_name, re.I):
        media_type = "VIDEO"
    elif source_url:
        media_type = "LINK"
    else:
        media_type = "IMAGE"
    base = {
        "title": title_from_source(source_url, text or file_name),
        "description": (text or "").strip()
        or "Лёжа или полулёжа, без резких рывков. 8–12 медленных повторов, пауза в верхней точке на 2 секунды. Можно делать во время сериала — если запыхались, просто уменьшите амплитуду.",
        "mediaType": media_type,
        "categories": guess_categories(blob),
        "suitability": "LOSE_WEIGHT" if "похуд" in blob.lower() else "MAINTAIN",
    }
    return _attach_visual(base)


def call_gemini(prompt: str, temperature: float = 0.7, media: dict | None = None):
    """JSON-ответ Gemini через google-genai. media = {"url", "mimeType"} — анализ видео/картинки."""
    full_prompt = f"{SYSTEM_RULES}\n\n{prompt}"
    if media:
        text = analyze_media(media["url"], media["mimeType"], full_prompt)
    else:
        text = generate_text(full_prompt, temperature=temperature)
    if not text:
        return None
    return extract_json(text) or {"raw": text}


def _attach_visual(base: dict) -> dict:
    visual = (
        normalize_visual_fields(base)
        if has_valid_visual_fields(base)
        else mock_visual_scenario(base.get("title", ""), base.get("description", ""))
    )
    return merge_exercise_with_visual(base, visual)


def _ensure_visual_cot(exercise: dict) -> dict:
    if has_valid_visual_fields(exercise):
        return merge_exercise_with_visual(exercise, exercise)
    prompt = f"""Упражнение уже разобрано. Сгенерируй ТОЛЬКО визуальный сценарий (Visual CoT) строго по description.

title: {exercise.get("title", "")}
description: {exercise.get("description", "")}

Верни JSON:
{{
{VISUAL_JSON_FIELDS}
}}"""
    ai = call_gemini(prompt, temperature=0.25)
    visual = (
        ai
        if ai and has_valid_visual_fields(ai)
        else mock_visual_scenario(exercise.get("title", ""), exercise.get("description", ""))
    )
    return merge_exercise_with_visual(exercise, visual)


def parse_exercise_input(
    source_url: str | None,
    text: str | None,
    file_name: str | None,
    media: dict | None = None,
) -> dict:
    payload = {"sourceUrl": source_url, "text": text, "fileName": file_name}
    prompt = f"""Разбери контент упражнения и верни JSON:
{{
  "title": "короткое русское название",
  "description": "техника для ленивого новичка, 2-4 предложения",
  "mediaType": "VIDEO" | "IMAGE" | "GIF" | "LINK",
  "categories": ["Для спины", "Для ленивых"],
  "suitability": "LOSE_WEIGHT" | "GAIN_MUSCLE" | "MAINTAIN",
{VISUAL_JSON_FIELDS}
}}
Шаг 1: title и description. Шаг 2: Visual CoT по description.
Категории только из списка: Для лица, Для шеи, Для спины, Для рук, Для ног, Для ягодиц, Для пресса, Для кора, Для ленивых.
Контент: {json.dumps(payload, ensure_ascii=False)}"""
    if media:
        prompt += "\nК запросу приложен файл (видео или фото упражнения): опиши именно то, что показано в нём."
    ai = call_gemini(prompt, temperature=0.35, media=media)
    if ai and ai.get("title") and ai.get("description"):
        categories = ai.get("categories") if isinstance(ai.get("categories"), list) and ai.get("categories") else guess_categories(text)
        parsed = {
            "title": ai["title"],
            "description": ai["description"],
            "mediaType": ai.get("mediaType") or "LINK",
            "categories": categories,
            "suitability": ai.get("suitability") or "MAINTAIN",
            "usesTwoFrameAnimation": ai.get("usesTwoFrameAnimation"),
            "visual_prompt": ai.get("visual_prompt"),
            "start_frame_prompt": ai.get("start_frame_prompt"),
            "end_frame_prompt": ai.get("end_frame_prompt"),
        }
        if has_valid_visual_fields(parsed):
            return merge_exercise_with_visual(parsed, parsed)
        return _ensure_visual_cot(parsed)
    return mock_parse(source_url, text, file_name)


def chat_with_coach(message: str, history: list | None, goal: str | None) -> dict:
    prompt = f"""Цель пользователя: {goal or "MAINTAIN"}.
История: {json.dumps((history or [])[-6:], ensure_ascii=False)}
Новое сообщение: {message}

Верни JSON:
{{
  "reply": "дружелюбный ответ тренера",
  "suggestions": [
    {{
      "title": "",
      "description": "",
      "categories": ["Для рук"],
      "mediaType": "IMAGE",
{VISUAL_JSON_FIELDS}
    }}
  ]
}}
Для каждого suggestion заполни Visual CoT. Дай 2-3 предложения упражнений, если пользователь просит тренировку или альтернативу. Если это просто болтовня — suggestions: []."""
    ai = call_gemini(prompt, temperature=0.45)
    if ai and ai.get("reply"):
        suggestions = ai.get("suggestions") if isinstance(ai.get("suggestions"), list) else []
        enriched = []
        for item in suggestions:
            if not item or not item.get("title") or not item.get("description"):
                enriched.append(item)
                continue
            base = {
                "title": item["title"],
                "description": item["description"],
                "categories": item.get("categories"),
                "mediaType": item.get("mediaType") or "IMAGE",
                "usesTwoFrameAnimation": item.get("usesTwoFrameAnimation"),
                "visual_prompt": item.get("visual_prompt"),
                "start_frame_prompt": item.get("start_frame_prompt"),
                "end_frame_prompt": item.get("end_frame_prompt"),
            }
            enriched.append(
                merge_exercise_with_visual(base, base)
                if has_valid_visual_fields(base)
                else _ensure_visual_cot(base)
            )
        return {"reply": ai["reply"], "suggestions": enriched}

    categories = guess_categories(message)
    pain = bool(re.search(r"боль|болит|запяст|колен|поясниц|шея", message.lower()))
    suggestions = [
        _attach_visual(
            {
                "title": "Щадящий вариант без упора" if pain else "Диванный сет под запрос",
                "description": (
                    "Убираем нагрузку с больного места. Движение маленькое, медленное, только пока комфортно. Если боль острая — сегодня пропускаем и лучше показать врачу."
                    if pain
                    else "Делаем прямо там, где вы сидите: 8–10 медленных повторов, дыхание спокойное, сериал можно не ставить на паузу."
                ),
                "categories": categories,
                "mediaType": "IMAGE",
            }
        ),
        _attach_visual(
            {
                "title": "Микро-пауза для циркуляции",
                "description": "Раз в серию — встать, потянуться вверх, мягко переступить с ноги на ногу 30 секунд. Это считается.",
                "categories": ["Для ног", "Для ленивых"],
                "mediaType": "IMAGE",
            }
        ),
    ]
    reply = (
        "Понял про дискомфорт. Ниже — мягкие замены без героизма. Если боль резкая или не проходит — это уже не про тренировку, а про врача."
        if pain
        else f"Собрал ленивые варианты под «{message[:80]}». Можно добавить в каталог одним касанием и я вплету их в план."
    )
    return {"reply": reply, "suggestions": suggestions}
