"""Shared success and error response envelopes."""

from datetime import UTC, datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiError(BaseModel):
    code: str
    message: str
    details: object | None = None


class ApiResponse(BaseModel, Generic[T]):
    success: bool = True
    message: str = "Request completed successfully."
    data: T
    error: ApiError | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    request_id: str | None = Field(default=None, serialization_alias="requestId")

    @classmethod
    def ok(
        cls,
        data: T,
        request_id: str | None = None,
        message: str = "Request completed successfully.",
    ) -> "ApiResponse[T]":
        return cls(data=data, request_id=request_id, message=message)


class ErrorResponse(BaseModel):
    success: bool = False
    message: str
    data: object | None = None
    error: ApiError
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    request_id: str | None = Field(default=None, serialization_alias="requestId")
