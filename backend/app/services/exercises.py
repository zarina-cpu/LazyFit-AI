from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models import Category, CategoryOnExercise, Exercise, new_id
from app.serializers import serialize_exercise


def _with_categories():
    return selectinload(Exercise.category_links).selectinload(CategoryOnExercise.category)


def list_exercises(db: Session, user_id: str) -> list[dict]:
    rows = db.scalars(
        select(Exercise)
        .options(_with_categories())
        .where(or_(Exercise.user_id.is_(None), Exercise.user_id == user_id, Exercise.is_custom.is_(False)))
        .order_by(Exercise.title.asc())
    ).all()
    unique = []
    seen = set()
    for item in rows:
        if item.id in seen:
            continue
        seen.add(item.id)
        unique.append(serialize_exercise(item))
    return unique


def get_or_create_category(db: Session, name: str) -> Category:
    category = db.scalar(select(Category).where(Category.name == name))
    if category:
        return category
    category = Category(id=new_id(), name=name)
    db.add(category)
    db.flush()
    return category


def save_parsed_exercise(db: Session, user_id: str, parsed: dict, extra: dict | None = None) -> dict:
    extra = extra or {}
    names = list(dict.fromkeys([*(parsed.get("categories") or []), "Для ленивых"]))
    exercise = Exercise(
        id=new_id(),
        title=parsed["title"],
        description=parsed["description"],
        media_type=parsed.get("mediaType") or extra.get("mediaType") or "LINK",
        media_url=extra.get("mediaUrl"),
        source_url=extra.get("sourceUrl"),
        is_custom=True,
        user_id=user_id,
    )
    db.add(exercise)
    db.flush()
    for name in names:
        category = get_or_create_category(db, name)
        db.add(CategoryOnExercise(exercise_id=exercise.id, category_id=category.id))
    db.flush()
    exercise = db.scalar(select(Exercise).options(_with_categories()).where(Exercise.id == exercise.id))
    out = serialize_exercise(exercise)
    for key in (
        "usesTwoFrameAnimation",
        "visual_prompt",
        "start_frame_prompt",
        "end_frame_prompt",
        "imageGeneration",
    ):
        if parsed.get(key) is not None:
            out[key] = parsed[key]
    return out
