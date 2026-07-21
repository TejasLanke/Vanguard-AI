"""Domain exceptions and standardized exception handlers."""

from datetime import UTC, datetime
from fastapi import FastAPI, Request
from fastapi.exceptions import HTTPException, RequestValidationError
from fastapi.responses import JSONResponse

from app.core.logging import get_logger
from app.schemas.common import ApiError, ErrorResponse


class VanguardException(Exception):
    """Base exception for expected application failures."""

    status_code = 500
    code = "internal_error"

    def __init__(self, message: str, details: object | None = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class ValidationException(VanguardException):
    status_code = 422
    code = "validation_error"


class NotFoundException(VanguardException):
    status_code = 404
    code = "not_found"


class ConfigurationException(VanguardException):
    status_code = 500
    code = "configuration_error"


class ServiceUnavailable(VanguardException):
    status_code = 503
    code = "service_unavailable"


class ExternalAPIException(VanguardException):
    status_code = 502
    code = "external_api_error"

    def __init__(
        self,
        message: str,
        details: object | None = None,
        *,
        status_code: int = 502,
        code: str = "external_api_error",
    ) -> None:
        super().__init__(message, details)
        self.status_code = status_code
        self.code = code


def _error_response(
    request: Request, code: str, message: str, details: object | None = None, status_code: int = 500
) -> JSONResponse:
    payload = ErrorResponse(
        success=False,
        message=message,
        error=ApiError(code=code, message=message, details=details),
        timestamp=datetime.now(UTC),
        request_id=request.state.request_id,
    )
    return JSONResponse(
        status_code=status_code, content=payload.model_dump(mode="json", by_alias=True)
    )


def register_exception_handlers(application: FastAPI) -> None:
    """Register handlers for domain, validation, and unexpected failures."""

    @application.exception_handler(VanguardException)
    async def vanguard_exception_handler(request: Request, exc: VanguardException) -> JSONResponse:
        get_logger(__name__).warning(
            "request_failed", extra={"request_id": request.state.request_id, "error": exc.code}
        )
        return _error_response(request, exc.code, exc.message, exc.details, exc.status_code)

    @application.exception_handler(RequestValidationError)
    async def request_validation_handler(
        request: Request, exc: RequestValidationError
    ) -> JSONResponse:
        return _error_response(
            request, "validation_error", "Request validation failed.", exc.errors(), 422
        )

    @application.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        message = (
            str(exc.detail)
            if isinstance(exc.detail, str)
            else "The request could not be completed."
        )
        return _error_response(
            request,
            "http_error",
            message,
            exc.detail if not isinstance(exc.detail, str) else None,
            exc.status_code,
        )

    @application.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        get_logger(__name__).exception(
            "unhandled_request_error", extra={"request_id": request.state.request_id}
        )
        return _error_response(
            request, "internal_error", "An unexpected error occurred.", None, 500
        )
