from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.db import get_db
from app.deps import require_user
from app.http import fail, ok
from app.models import Comment, User, new_id
from app.serializers import serialize_comment

router = APIRouter()


class CommentBody(BaseModel):
    text: str | None = None
    contextType: str | None = None
    contextId: str | None = None


@router.post("/api/comments")
def create_comment(body: CommentBody, user: User = Depends(require_user), db: Session = Depends(get_db)):
    text = (body.text or "").strip()
    context_type = body.contextType or ""
    context_id = body.contextId or ""
    if not text or not context_type or not context_id:
        return fail("Пустая заметка", 400)
    comment = Comment(
        id=new_id(),
        user_id=user.id,
        context_type=context_type,
        context_id=context_id,
        text=text,
    )
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return ok({"comment": serialize_comment(comment)})
