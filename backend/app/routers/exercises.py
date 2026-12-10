from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_user
from app.http import fail, ok
from app.models import User
from app.services.exercises import list_exercises, save_parsed_exercise

router = APIRouter()


class ExerciseBody(BaseModel):
    title: str | None = None
    description: str | None = None
    categories: list[str] | None = None
    mediaType: str | None = None


@router.get("/api/exercises")
def get_exercises(user: User = Depends(require_user), db: Session = Depends(get_db)):
    return ok({"exercises": list_exercises(db, user.id)})


@router.post("/api/exercises")
def create_exercise(body: ExerciseBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    if not body.title or not body.description:
        return fail("Нужны название и описание", 400)
    exercise = save_parsed_exercise(
        db,
        user.id,
        {
            "title": body.title,
            "description": body.description,
            "categories": body.categories or ["Для ленивых"],
            "mediaType": body.mediaType or "IMAGE",
        },
    )
    db.commit()
    return ok({"exercise": exercise})
