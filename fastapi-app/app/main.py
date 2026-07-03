import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config import get_settings
from app.database.db import init_db
from app.database.async_db import init_async_db
from app.routers import register_routers
from app.utils.errors import AppError
from app.utils.response import error_response
from app.utils.logger import configure_logging

settings = get_settings()
logger = configure_logging(settings.log_level)

app = FastAPI(title="Task Management API (FastAPI)", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

init_db()
register_routers(app)


@app.on_event("startup")
async def on_startup():
    await init_async_db()


@app.exception_handler(AppError)
async def handle_app_error(request: Request, exc: AppError):
    logger.warning("AppError: %s", exc.message)
    return error_response(exc.message, exc.status_code, exc.errors)


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    # Reformats Pydantic's default error shape into our consistent envelope,
    # grouped by field name (mirrors the Flask/Marshmallow error shape).
    errors = {}
    for err in exc.errors():
        field = ".".join(str(loc) for loc in err["loc"] if loc != "body")
        errors.setdefault(field, []).append(err["msg"])
    logger.warning("Validation error: %s", errors)
    return error_response("Invalid request data", 422, errors)


@app.exception_handler(StarletteHTTPException)
async def handle_http_exception(request: Request, exc: StarletteHTTPException):
    return error_response(exc.detail, exc.status_code)


@app.exception_handler(Exception)
async def handle_unexpected(request: Request, exc: Exception):
    logger.exception("Unhandled exception")
    return error_response("Internal server error", 500)


@app.get("/health")
def health():
    return {"status": "ok"}


logger.info("FastAPI app created (environment=%s)", settings.environment)
