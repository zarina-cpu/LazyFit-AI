from datetime import datetime

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_user
from app.http import ok
from app.models import User
from app.serializers import serialize_user_public

router = APIRouter()
GOALS = {"LOSE_WEIGHT", "GAIN_MUSCLE", "MAINTAIN"}


class ProfileBody(BaseModel):
    name: str | None = None
    targetGoal: str | None = None


@router.patch("/api/profile")
def update_profile(body: ProfileBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    if isinstance(body.name, str):
        user.name = body.name.strip()[:80]
    if body.targetGoal in GOALS:
        user.target_goal = body.targetGoal
    user.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user)
    return ok({"user": serialize_user_public(user)})
