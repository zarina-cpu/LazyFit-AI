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

    # Фиксированный демо-код и demoCode в ответе — только в development.
    # Иначе без SMS-провайдера любой мог бы войти в чужой аккаунт с кодом 123456.
    demo = settings.environment == "development"
    if not demo and not settings.sms_provider:
        return fail("Вход по телефону пока недоступен", 503)

    db.execute(delete(OtpVerification).where(OtpVerification.phone == phone))
    code = "123456" if demo else str(randint(100000, 999999))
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
    if demo:
        payload["demoCode"] = code
    return ok(payload)
