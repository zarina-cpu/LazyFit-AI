from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_user
from app.http import fail, ok
from app.models import User, WorkoutLog, new_id
from app.serializers import serialize_log

router = APIRouter()


def today_iso() -> str:
    now = datetime.now()
    return f"{now.year:04d}-{now.month:02d}-{now.day:02d}"


class LogBody(BaseModel):
    exerciseId: str | None = None
    date: str | None = None
    done: bool = False


@router.post("/api/log")
def upsert_log(body: LogBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    exercise_id = body.exerciseId or ""
    date = body.date or today_iso()
    if not exercise_id:
        return fail("Нет упражнения", 400)
    log = db.scalar(
        select(WorkoutLog).where(
            WorkoutLog.user_id == user.id,
            WorkoutLog.exercise_id == exercise_id,
            WorkoutLog.date == date,
        )
    )
    if log:
        log.done = body.done
    else:
        log = WorkoutLog(
            id=new_id(),
            user_id=user.id,
            exercise_id=exercise_id,
            date=date,
            done=body.done,
        )
        db.add(log)
    db.commit()
    db.refresh(log)
    return ok({"log": serialize_log(log)})
