"""Shared configuration and transport behavior for SIEM HTTP clients."""

import asyncio
from dataclasses import dataclass

import httpx

from app.core.exceptions import ExternalAPIException
from app.core.logging import get_logger


@dataclass(frozen=True)
class ClientConfig:
    """Connection settings passed into an external client."""

    base_url: str | None
    timeout: float
    headers: dict[str, str]
    auth: httpx.BasicAuth | None = None
    verify_ssl: bool = True
    max_retries: int = 2


class BaseExternalClient:
    """Reusable async HTTP transport with bounded retries and stable error mapping."""

    def __init__(self, config: ClientConfig) -> None:
        self.config = config
        self.logger = get_logger(self.__class__.__name__)

    @property
    def endpoint(self) -> str:
        """Return a credential-free endpoint label for logs and DTOs."""

        return self.config.base_url or "not-configured"

    async def request(self, method: str, path: str, **kwargs: object) -> object:
        """Execute a JSON request with bounded retries for transient transport failures."""

        if not self.config.base_url:
            raise ExternalAPIException(
                "External service URL is not configured.",
                code="configuration_error",
                status_code=500,
            )
        url = f"{self.config.base_url.rstrip('/')}/{path.lstrip('/')}"
        last_error: Exception | None = None
        for attempt in range(self.config.max_retries + 1):
            try:
                async with httpx.AsyncClient(
                    timeout=self.config.timeout,
                    verify=self.config.verify_ssl,
                    headers=self.config.headers,
                    auth=self.config.auth,
                ) as client:
                    response = await client.request(method, url, **kwargs)
                self.logger.info(
                    "external_request",
                    extra={
                        "endpoint": self.endpoint,
                        "method": method,
                        "status": response.status_code,
                        "attempt": attempt + 1,
                    },
                )
                if response.status_code >= 400:
                    self._raise_for_status(response)
                payload = response.json()
                return payload
            except ExternalAPIException:
                self.logger.warning(
                    "external_request_failed",
                    extra={"endpoint": self.endpoint, "method": method, "attempt": attempt + 1},
                )
                raise
            except httpx.TimeoutException as exc:
                last_error = exc
                self.logger.warning(
                    "external_request_timeout",
                    extra={"endpoint": self.endpoint, "method": method, "attempt": attempt + 1},
                )
                if attempt >= self.config.max_retries:
                    raise ExternalAPIException(
                        "External service request timed out.",
                        code="external_timeout",
                        status_code=504,
                    ) from exc
            except httpx.ConnectError as exc:
                last_error = exc
                self.logger.warning(
                    "external_connection_failed",
                    extra={"endpoint": self.endpoint, "method": method, "attempt": attempt + 1},
                )
                message = str(exc).lower()
                if "ssl" in message or "certificate" in message:
                    raise ExternalAPIException(
                        "External service SSL verification failed.",
                        code="external_ssl_error",
                        status_code=502,
                    ) from exc
                if attempt >= self.config.max_retries:
                    raise ExternalAPIException(
                        "External service is unreachable.",
                        code="external_unreachable",
                        status_code=503,
                    ) from exc
            except httpx.TransportError as exc:
                last_error = exc
                self.logger.warning(
                    "external_transport_failed",
                    extra={"endpoint": self.endpoint, "method": method, "attempt": attempt + 1},
                )
                if attempt >= self.config.max_retries:
                    raise ExternalAPIException(
                        "External service is unreachable.",
                        code="external_unreachable",
                        status_code=503,
                    ) from exc
            await asyncio.sleep(0.2 * (attempt + 1))
        raise ExternalAPIException("External service request failed.") from last_error

    @staticmethod
    def _raise_for_status(response: httpx.Response) -> None:
        """Map upstream HTTP statuses to stable application errors."""

        status_map = {
            400: ("invalid_query", "Elasticsearch rejected the query DSL."),
            401: ("external_authentication_failed", "External service authentication failed."),
            403: ("external_forbidden", "External service rejected the request."),
            404: ("external_not_found", "Requested external resource was not found."),
            429: ("external_rate_limited", "External service rate limit exceeded."),
        }
        code, message = status_map.get(
            response.status_code, ("external_api_error", "External service returned an error.")
        )
        status_code = 400 if response.status_code == 400 else 502
        raise ExternalAPIException(
            message, {"upstream_status": response.status_code}, status_code=status_code, code=code
        )
