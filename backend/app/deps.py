from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import User


def require_user(
    x_user_id: str | None = Header(default=None, alias="X-User-Id"),
    x_internal_secret: str | None = Header(default=None, alias="X-Internal-Secret"),
    db: Session = Depends(get_db),
) -> User:
    if not x_user_id:
        raise HTTPException(status_code=401, detail="Нужно войти")
    if x_internal_secret != settings.auth_secret:
        raise HTTPException(status_code=401, detail="Нужно войти")
    user = db.get(User, x_user_id)
    if not user:
        raise HTTPException(status_code=401, detail="Нужно войти")
    return user
