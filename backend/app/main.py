from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import settings
from app.db import Base, engine
from app.routers import ai, auth, comments, exercises, logs, profile, uploads

app = FastAPI(title="LazyFit API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(ai.router)
app.include_router(exercises.router)
app.include_router(comments.router)
app.include_router(logs.router)
app.include_router(profile.router)
app.include_router(uploads.router)


@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)


@app.exception_handler(HTTPException)
async def http_error(_request: Request, exc: HTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "Ошибка"
    return JSONResponse({"error": message}, status_code=exc.status_code)


@app.get("/health")
def health():
    return {"ok": True}
