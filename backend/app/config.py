from pathlib import Path

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = Path(__file__).resolve().parents[1]

DEFAULT_AUTH_SECRET = "local-dev-secret-lazyfit-ai-please-replace-in-prod-32b"
DEFAULT_CORS = "http://localhost:3000,http://localhost:3001,http://127.0.0.1:3000,http://127.0.0.1:3001"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT / ".env", BACKEND_DIR / ".env"),
        extra="ignore",
    )

    sqlalchemy_url: str = ""
    auth_secret: str = DEFAULT_AUTH_SECRET
    gemini_api_key: str = ""
    environment: str = "development"
    sms_provider: str = ""

    supabase_url: str = ""
    supabase_service_role_key: str = ""
    supabase_bucket: str = "uploads"
    max_upload_mb: int = 50
    cors_origins: str = DEFAULT_CORS

    @model_validator(mode="after")
    def _require_real_secret_in_production(self):
        # X-Internal-Secret — единственная защита между Vercel и FastAPI: в проде дефолт недопустим.
        if self.environment == "production" and (
            not self.auth_secret or self.auth_secret == DEFAULT_AUTH_SECRET or len(self.auth_secret) < 32
        ):
            raise RuntimeError(
                "AUTH_SECRET не задан или слишком простой (нужно не меньше 32 символов). "
                "Задайте AUTH_SECRET в переменных окружения Render, он должен совпадать со значением на Vercel."
            )
        return self

    @property
    def db_url(self) -> str:
        url = self.sqlalchemy_url.strip()
        if url:
            # Supabase/Heroku отдают postgres://, SQLAlchemy + psycopg3 ждёт postgresql+psycopg://
            for prefix in ("postgres://", "postgresql://"):
                if url.startswith(prefix):
                    return "postgresql+psycopg://" + url[len(prefix):]
            return url
        db_path = (ROOT / "prisma" / "dev.db").resolve().as_posix()
        return f"sqlite:///{db_path}"

    @property
    def cors_list(self) -> list[str]:
        return [item.strip() for item in self.cors_origins.split(",") if item.strip()]

    @property
    def storage_enabled(self) -> bool:
        return bool(self.supabase_url and self.supabase_service_role_key)

    @property
    def supabase_base(self) -> str:
        return self.supabase_url.rstrip("/")

    @property
    def uploads_dir(self) -> Path:
        return ROOT / "public" / "uploads"


settings = Settings()
