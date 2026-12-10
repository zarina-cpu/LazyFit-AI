VISUAL_STYLE_SUFFIX = (
    "Minimalist clean interior, warm beige and pastel peach wall, soft natural daylight, "
    "a woman in an olive green t-shirt, black leggings, and white socks, realistic photography"
)

VISUAL_COT_RULES = f"""ВИЗУАЛИЗАЦИЯ (Visual CoT, обязательный шаг перед любой картинкой/видео/двухкадровой анимацией):
1. Сначала прочитай поле description (техника на русском). Визуал должен на 100% совпадать с текстом — никаких «догадок» против описания.
2. Сформируй промпты ТОЛЬКО на английском.
3. Анатомия и опора: для каждой части тела укажи контакт с полом/мебелью (спина на диване, стопы на полу перед диване, таз на краю, колени согнуты под 90°, и т.д.).
4. Обязательный инвентарь: любой предмет из title или description (подушка, ковёр, диван, бутылка, стена, холодильник) — явно в кадре с позицией.
5. Камера: fixed side-view camera, medium full shot, no camera cuts, consistent framing.
6. Двухкадровая анимация: usesTwoFrameAnimation true — start_frame_prompt и end_frame_prompt; неподвижные части идентичны, меняется только рабочая амплитуда.
7. visual_prompt — общая сцена, согласованная с description.
8. В КОНЦЕ каждого промпта добавь дословно: {VISUAL_STYLE_SUFFIX}"""

VISUAL_JSON_FIELDS = """  "usesTwoFrameAnimation": true | false,
  "visual_prompt": "English, full scene: anatomy, props, camera",
  "start_frame_prompt": "English start pose (required if usesTwoFrameAnimation)",
  "end_frame_prompt": "English end pose (required if usesTwoFrameAnimation)"""


def append_visual_style(prompt: str | None) -> str:
    if not prompt or not isinstance(prompt, str):
        return ""
    trimmed = prompt.strip()
    if VISUAL_STYLE_SUFFIX in trimmed:
        return trimmed
    return f"{trimmed.rstrip('.')}. {VISUAL_STYLE_SUFFIX}"


def _has_english(text: str | None) -> bool:
    return bool(text and len(text.strip()) > 40 and any(c.isascii() and c.isalpha() for c in text))


def has_valid_visual_fields(obj: dict | None) -> bool:
    if not obj or not _has_english(obj.get("visual_prompt")):
        return False
    if obj.get("usesTwoFrameAnimation") is False:
        return True
    return _has_english(obj.get("start_frame_prompt")) and _has_english(obj.get("end_frame_prompt"))


def normalize_visual_fields(raw: dict | None) -> dict:
    raw = raw or {}
    uses_two = raw.get("usesTwoFrameAnimation") is not False
    visual = {
        "usesTwoFrameAnimation": uses_two,
        "visual_prompt": append_visual_style(raw.get("visual_prompt") or ""),
        "start_frame_prompt": append_visual_style(raw.get("start_frame_prompt") or ""),
        "end_frame_prompt": append_visual_style(raw.get("end_frame_prompt") or ""),
    }
    if not uses_two:
        visual["start_frame_prompt"] = ""
        visual["end_frame_prompt"] = ""
    return visual


def build_image_generation_requests(visual: dict) -> list[dict]:
    v = normalize_visual_fields(visual)
    if v["usesTwoFrameAnimation"] and v["start_frame_prompt"] and v["end_frame_prompt"]:
        return [
            {"slot": "a", "prompt": v["start_frame_prompt"]},
            {"slot": "b", "prompt": v["end_frame_prompt"]},
        ]
    if v["visual_prompt"]:
        return [{"slot": "single", "prompt": v["visual_prompt"]}]
    return []


_PROP_HINTS = [
    ("подушк", "a beige throw pillow placed exactly as described"),
    ("диван", "a modern light-gray fabric sofa"),
    ("ковр", "a soft area rug on the floor"),
    ("бутылк", "two 0.5L water bottles used as light hand weights"),
    ("холодильник", "a white refrigerator beside the woman for balance"),
]


def mock_visual_scenario(title: str = "", description: str = "") -> dict:
    import re

    blob = f"{title} {description}"
    props = [en for key, en in _PROP_HINTS if re.search(key, blob, re.I)]
    props_line = f"Props in frame: {'; '.join(props)}." if props else "No extra props."
    camera = "fixed side-view camera, medium full shot, no camera cuts, consistent framing"

    feet_floor = bool(re.search(r"стоп.*пол|ног.*на полу", blob, re.I))
    on_sofa = bool(re.search(r"диван", blob, re.I))
    bridge = bool(re.search(r"мост|таз|ягодиц", blob, re.I))
    one_leg = bool(re.search(r"одной ног", blob, re.I))
    pillow = bool(re.search(r"подушк|колен", blob, re.I))

    anatomy = (
        "Woman performs the exercise exactly as in the Russian technique text; "
        "every support point matches the description."
    )
    if on_sofa and feet_floor:
        anatomy = (
            "Upper back and head on the sofa cushion, pelvis at the front edge of the seat, "
            "hips bent, both feet flat on the floor in front of the sofa, knees bent about 90 degrees."
        )
    elif pillow and re.search(r"сжим|между колен", blob, re.I):
        anatomy = (
            "Lying on back as described; a throw pillow clearly visible squeezed between both knees."
        )
    elif bridge and one_leg:
        anatomy = (
            "Lying on back; one foot flat on floor, the other leg elevated — only ONE foot on floor."
        )

    base = f"{anatomy} {props_line} {camera}."
    visual_prompt = append_visual_style(base)

    if bridge:
        start = append_visual_style(f"{base} Start: hips lowered toward floor.")
        end = append_visual_style(f"{base} End: hips raised in bridge, same camera and background.")
    else:
        start = append_visual_style(f"{base} Start: beginning of range of motion.")
        end = append_visual_style(f"{base} End: end of range; furniture unchanged.")

    return {
        "usesTwoFrameAnimation": True,
        "visual_prompt": visual_prompt,
        "start_frame_prompt": start,
        "end_frame_prompt": end,
    }


def merge_exercise_with_visual(exercise: dict, visual: dict) -> dict:
    normalized = normalize_visual_fields(visual)
    return {
        **exercise,
        **normalized,
        "imageGeneration": build_image_generation_requests(normalized),
    }
