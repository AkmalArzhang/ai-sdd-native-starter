import logging
from collections.abc import Mapping

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pymongo.errors import PyMongoError
from starlette.exceptions import HTTPException

from app.schemas.common import ErrorDetail, ErrorResponse

logger = logging.getLogger(__name__)

COMMON_ERRORS: dict[int | str, dict[str, object]] = {
    422: {"model": ErrorResponse, "description": "Invalid input"},
    500: {"model": ErrorResponse, "description": "Unexpected error"},
    503: {"model": ErrorResponse, "description": "Service unavailable"},
}
AUTH_ERROR: dict[int | str, dict[str, object]] = {
    401: {"model": ErrorResponse, "description": "Valid Clerk session required"}
}
NOT_FOUND: dict[int | str, dict[str, object]] = {
    404: {"model": ErrorResponse, "description": "Note not found"}
}


class AppError(Exception):
    def __init__(self, status: int, code: str, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.code = code


def error_response(
    status: int,
    detail: ErrorDetail,
    headers: Mapping[str, str] | None = None,
) -> JSONResponse:
    return JSONResponse(
        ErrorResponse(error=detail).model_dump(), status_code=status, headers=headers
    )


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def application_error(_: Request, error: AppError) -> JSONResponse:
        headers = {"WWW-Authenticate": "Bearer"} if error.status == 401 else None
        return error_response(
            error.status, ErrorDetail(code=error.code, message=str(error)), headers
        )

    @app.exception_handler(RequestValidationError)
    async def validation_error(_: Request, error: RequestValidationError) -> JSONResponse:
        fields = sorted({".".join(map(str, item["loc"])) for item in error.errors()})
        detail = ErrorDetail(
            code="invalid_input", message="Check the request fields.", fields=fields
        )
        return error_response(422, detail)

    @app.exception_handler(HTTPException)
    async def http_error(_: Request, error: HTTPException) -> JSONResponse:
        detail = ErrorDetail(code="http_error", message=str(error.detail))
        return error_response(error.status_code, detail, error.headers)

    @app.exception_handler(PyMongoError)
    async def database_error(request: Request, error: PyMongoError) -> JSONResponse:
        logger.warning(
            "database_error request_id=%s type=%s", request.state.request_id, type(error).__name__
        )
        return error_response(
            503, ErrorDetail(code="database_unavailable", message="Database unavailable.")
        )
