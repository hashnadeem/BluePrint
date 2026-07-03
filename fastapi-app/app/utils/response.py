from typing import Any, Optional
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder


def success_response(data: Any = None, message: str = "OK", status_code: int = 200, meta: Optional[dict] = None):
    payload = {"success": True, "message": message, "data": jsonable_encoder(data)}
    if meta is not None:
        payload["meta"] = meta
    return JSONResponse(content=payload, status_code=status_code)


def error_response(message: str, status_code: int = 400, errors: Optional[dict] = None):
    payload = {"success": False, "message": message, "errors": errors}
    return JSONResponse(content=payload, status_code=status_code)
