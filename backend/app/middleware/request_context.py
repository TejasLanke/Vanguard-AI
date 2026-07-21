"""Request ID, timing, and access logging middleware."""

import time
from uuid import uuid4

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

from app.core.logging import get_logger


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Attach a request ID and execution timing to every response."""

    async def dispatch(self, request: Request, call_next) -> Response:
        request_id = request.headers.get("X-Request-ID", str(uuid4()))
        request.state.request_id = request_id
        started = time.perf_counter()
        try:
            response = await call_next(request)
        finally:
            elapsed_ms = round((time.perf_counter() - started) * 1000, 2)
            get_logger(__name__).info(
                "request_completed",
                extra={
                    "request_id": request_id,
                    "duration_ms": elapsed_ms,
                    "method": request.method,
                    "path": request.url.path,
                },
            )
        response.headers["X-Request-ID"] = request_id
        response.headers["X-Execution-Time-MS"] = str(elapsed_ms)
        return response
