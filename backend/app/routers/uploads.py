from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.config import settings
from app.deps import require_user
from app.http import ok
from app.models import User
from app.services.storage import StorageError, create_signed_upload
from fastapi.responses import JSONResponse

router = APIRouter()


class SignBody(BaseModel):
    filename: str
    contentType: str
    size: int


@router.post("/api/uploads/sign")
def sign_upload(body: SignBody, user: User = Depends(require_user)):
    if not settings.storage_enabled:
        return JSONResponse({"error": "Хранилище не настроено", "storage": False}, status_code=501)
    try:
        return ok(create_signed_upload(user.id, body.filename, body.contentType, body.size))
    except StorageError as error:
        return JSONResponse({"error": str(error)}, status_code=error.status)
