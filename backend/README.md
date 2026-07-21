# Vanguard AI Backend

FastAPI foundation for Vanguard AI's conversational SIEM assistant. This sprint intentionally stops at architecture and API contracts. The backend does not call Gemini, Elasticsearch, Wazuh, PostgreSQL, or any other external service.

## Setup

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

Swagger UI is available at `http://localhost:8000/docs`.

## Architecture

```text
backend/
  app/
    api/routes/      Thin HTTP adapters and OpenAPI contracts
    clients/         Future Gemini, Elastic, and Wazuh HTTP seams
    core/            Settings, logging, and exception infrastructure
    dependencies/    FastAPI request-scoped dependency providers
    middleware/      Request ID, timing, access logging, and CORS wiring
    schemas/         Pydantic request, response, and envelope models
    services/        Use-case boundaries with placeholder responses
    main.py          Application factory and lifecycle
  tests/             API, service, and fixture test boundaries
```

`models/`, database adapters, and integration-specific tools are deliberately absent until their respective sprints begin. The service and client seams are the extension points for those additions.

## API contracts

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/health` | Process health, without external probes |
| GET | `/version` | Backend contract version |
| POST | `/api/chat` | Accept an investigation prompt |
| POST | `/api/query` | Prepare a future SIEM query |
| GET | `/api/schema` | Request future schema metadata |
| POST | `/api/report` | Request a future report job |
| GET | `/api/settings` | Read UI-safe settings |
| PUT | `/api/settings` | Validate and echo UI settings |

All responses use a common envelope with `success`, `message`, `data`, `error`, `timestamp`, and `request_id`. Validation and server failures use the same envelope shape with an `ApiError` object.

## Request flow

1. Middleware creates or accepts `X-Request-ID`, measures execution time, and logs the request.
2. FastAPI validates the request against a Pydantic schema.
3. A router resolves a request-scoped service through dependency injection.
4. The service returns a placeholder response through a typed schema.
5. The response envelope includes the request ID and timing headers.

## Sprint 3 integration

Elasticsearch and Wazuh adapters should be implemented inside `app/clients/`, using the existing configuration and `BaseExternalClient`. Query and schema behavior belongs in `ElasticService`/`SchemaService`; routers should remain unchanged. Gemini orchestration can be added as an `AgentService` that composes `MemoryService`, schema lookup, query execution, and report/chart services. Authentication and PostgreSQL should be introduced behind new dependencies and repositories rather than inside routers.

## Environment

See `.env.example`. Secrets are read through `pydantic-settings` and are not returned by any endpoint. No client opens a connection during startup.
