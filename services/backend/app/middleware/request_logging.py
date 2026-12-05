import json
import logging
from time import perf_counter
from uuid import uuid4

from fastapi import Request, Response
from starlette.middleware.base import RequestResponseEndpoint

from app.exceptions import error_response
from app.schemas.common import ErrorDetail

logger = logging.getLogger("uvicorn.error")


async def log_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
    started = perf_counter()
    request_id = uuid4().hex
    request.state.request_id = request_id
    try:
        response = await call_next(request)
    except Exception as exc:
        # Keep exception payloads containing provider or user data out of the logs.
        logger.error("unexpected_error request_id=%s type=%s", request_id, type(exc).__name__)
        response = error_response(
            500, ErrorDetail(code="internal_error", message="Unexpected server error.")
        )
    response.headers["X-Request-ID"] = request_id
    route = request.scope.get("route")
    logger.info(
        "%s",
        json.dumps(
            {
                "event": "request",
                "request_id": request_id,
                "method": request.method,
                "route": getattr(route, "path", None),
                "status": response.status_code,
                "duration_ms": round((perf_counter() - started) * 1000),
            }
        ),
    )
    return response
