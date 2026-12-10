from datetime import datetime, timedelta
from random import randint

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import OtpVerification, new_id
from app.http import fail, ok

router = APIRouter()


class OtpBody(BaseModel):
    phone: str | None = None


@router.post("/api/auth/otp")
def create_otp(body: OtpBody, db: Session = Depends(get_db)):
    phone = (body.phone or "").strip()
    if len(phone) < 6:
        return fail("Укажите телефон", 400)

    db.execute(delete(OtpVerification).where(OtpVerification.phone == phone))
    production = settings.environment == "production" and bool(settings.sms_provider)
    code = str(randint(100000, 999999)) if production else "123456"
    db.add(
        OtpVerification(
            id=new_id(),
            phone=phone,
            code=code,
            expires_at=datetime.utcnow() + timedelta(minutes=10),
        )
    )
    db.commit()
    payload = {"ok": True}
    if code == "123456":
        payload["demoCode"] = code
    return ok(payload)
