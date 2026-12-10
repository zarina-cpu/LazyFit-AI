from fastapi.responses import JSONResponse


def fail(message: str, status: int = 400) -> JSONResponse:
    return JSONResponse({"error": message}, status_code=status)


def ok(payload: dict, status: int = 200) -> JSONResponse:
    return JSONResponse(payload, status_code=status)
