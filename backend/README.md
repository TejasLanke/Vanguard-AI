# Vanguard AI Backend

FastAPI backend for Vanguard AI's conversational SIEM assistant. Sprint 6 adds PostgreSQL persistence, JWT authentication, and user-owned investigation data on top of the provider-agnostic Gemini agent and registered SIEM tools.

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

The project pins a known-compatible Python 3.11+ stack in `pyproject.toml`: FastAPI 0.139.2, google-genai 2.6.0, Pydantic 2.13.4, pydantic-settings 2.14.2, httpx 0.28.1, Uvicorn 0.51.0, pytest 9.1.1, pytest-asyncio 1.4.0, and Ruff 0.15.22. Exact pins avoid pip resolver backtracking during setup.

## Architecture

```text
backend/
  app/
    api/routes/      Thin HTTP adapters and OpenAPI contracts
    ai/              Provider-neutral agent, prompts, context, tools, and orchestration
    clients/         Gemini transport plus real Elastic/Wazuh HTTP clients
    core/            Settings, logging, and exception infrastructure
    dependencies/    FastAPI request-scoped dependency providers
    middleware/      Request ID, timing, access logging, and CORS wiring
    schemas/         Pydantic request, response, and envelope models
    services/        Query, health, schema, settings, and chat use cases
    main.py          Application factory and lifecycle
  tests/             API, service, and fixture test boundaries
```

`models/`, database adapters, and integration-specific tools are deliberately absent until their respective sprints begin. The service and client seams are the extension points for those additions.

## API contracts

| Method | Route | Purpose |
| --- | --- | --- |
| GET | `/health` | Process health, without external probes |
| GET | `/api/health` | Compatibility alias for backend health |
| GET | `/version` | Backend contract version |
| GET | `/api/elastic/health` | Elasticsearch cluster health |
| GET | `/api/elastic/test` | Connection test with normalized status |
| GET | `/api/elastic/cluster` | Elasticsearch cluster metadata |
| GET | `/api/elastic/indices` | Available indices |
| POST | `/api/chat` | Accept an investigation prompt |
| POST | `/api/query` | Execute raw Elasticsearch DSL |
| GET | `/api/schema?index=<index>&refresh=false` | Flatten mappings and cache schema fields |
| POST | `/api/report` | Request a future report job |
| GET | `/api/settings` | Read UI-safe settings |
| PUT | `/api/settings` | Validate and echo UI settings |

All responses use a common envelope with `success`, `message`, `data`, `error`, `timestamp`, and `requestId`. Validation and server failures use the same envelope shape with an `ApiError` object.

## Request flow

1. Middleware creates or accepts `X-Request-ID`, measures execution time, and logs the request.
2. FastAPI validates the request against a Pydantic schema.
3. A router resolves a request-scoped service through dependency injection.
4. The service calls a configured client and normalizes the upstream response through a typed schema. Chat requests flow through the agent and tool registry before any SIEM service is called.
5. The response envelope includes the request ID and timing headers.

## Configuration

Copy `.env.example` to `.env` and set `ELASTIC_URL`. Authentication supports either:

- `ELASTIC_USERNAME` + `ELASTIC_PASSWORD` for Basic Authentication
- `ELASTIC_API_KEY` for API key authentication

Set `VERIFY_SSL=false` only for a trusted local development instance with a self-signed certificate. `REQUEST_TIMEOUT` controls each HTTP request, and transient network failures are retried with bounded backoff. Credentials are never logged or returned by the API.

## Connecting to Elasticsearch

```text
ELASTIC_URL=https://elastic.example.local:9200
ELASTIC_API_KEY=replace-me
VERIFY_SSL=true
```

Then use `/api/elastic/test`, `/api/elastic/health`, `/api/elastic/cluster`, and `/api/elastic/indices`. Query execution requires a selected index and raw DSL body:

```json
{
  "index": "security-events-*",
  "query": {"query": {"match_all": {}}}
}
```

The backend does not generate fields or DSL in `/api/query`; it sends exactly the validated query body supplied by the caller. The Sprint 4 agent can generate DSL only after using `get_schema`, then delegates execution to the same service.

## Connecting to Wazuh

For a Wazuh deployment exposing Elasticsearch/OpenSearch, configure `WAZUH_URL`, `WAZUH_USERNAME`, `WAZUH_PASSWORD`, and `VERIFY_SSL`. `WazuhClient` reuses the same read-only index, mapping, health, and search transport. Native Wazuh alert management is intentionally not implemented in Sprint 3.

## Sprint 4 agent integration

Elasticsearch and Wazuh adapters are implemented inside `app/clients/`, using the shared `BaseExternalClient`. The Gemini transport is isolated in `GeminiClient`; `GeminiAgent` knows only the provider contract and `ToolRegistry`. Query and schema behavior remains in `ElasticService`/`SchemaService`; routers remain thin. A future OpenAI provider can implement the same provider boundary without changing tools or services.

## Sprint 5 reports, charts, and sessions

Sprint 5 added structured report generation, chart transformation, and HTML/PDF export. Sprint 6 replaces the earlier process-local session/report stores with PostgreSQL repositories. Chat turns are persisted by `PersistentSessionService`; `ReportGenerator` consumes those records and never calls Gemini directly. Chart builders consume structured aggregation results captured by the agent tools.

Report endpoints are `POST /api/report`, `GET /api/report/{id}`, and `GET /api/report/{id}/export?format=html|pdf`. Session endpoints are `GET /api/session`, `GET /api/session/{id}`, and `DELETE /api/session/{id}`. Deployment, notifications, background jobs, and expanded RBAC remain out of scope.

## Common troubleshooting

- `configuration_error`: set `ELASTIC_URL` or `WAZUH_URL` in `.env`.
- `external_authentication_failed`: verify credentials or API key and confirm the configured user has read-only permissions.
- `external_ssl_error`: install the correct CA or use `VERIFY_SSL=false` only for local development.
- `external_unreachable` / `external_timeout`: verify routing, firewall rules, and `REQUEST_TIMEOUT`.
- `invalid_query`: validate the raw DSL against the target Elasticsearch/OpenSearch version and index mapping.

## Sprint 6 persistence and authentication

Sprint 6 uses async SQLAlchemy 2 with PostgreSQL and a repository layer. The persistent tables cover users, investigation sessions, messages, tool calls, reports, export history, user settings, and saved connections. Services never issue raw SQL; they use repositories.

Authentication uses registration/login endpoints under `/api/auth`, scrypt password hashes, short-lived JWT access tokens, and the `authenticated`/`administrator` role boundary. Chat, sessions, reports, settings, and report exports require a bearer token. Logout is intentionally stateless: the client clears its access token, while token expiration limits its lifetime.

### Local database setup

1. Create a PostgreSQL database and user, then copy `.env.example` to `.env`.
2. Set `DATABASE_URL` and replace `JWT_SECRET` with a random value of at least 32 characters.
3. Run `python scripts/init_db.py` from `backend` (it safely applies the current local schema additions), or apply `migrations/001_initial.sql` and, for an existing Sprint 6 database, `migrations/002_settings_credentials.sql` with PostgreSQL.
4. Start FastAPI with `uvicorn app.main:app --reload`.

The application does not connect to PostgreSQL during import or startup; database access occurs per protected request. This keeps health checks and documentation tooling usable before local credentials are configured.

### MVP verification checklist

1. Register and log in through `/login`; confirm the response contains a bearer token and `/api/auth/me` returns the user.
2. Open the dashboard settings dialog, add a Wazuh Indexer or Elasticsearch connection, select it as the default, and test it. Environment settings remain a development fallback only.
3. Send a chat request with the bearer token. Verify `get_schema`, tool execution, and the structured response.
4. Generate a report, inspect its timeline/charts, download HTML and PDF, and confirm export history is recorded.
5. Restart FastAPI, log in again, list sessions, and resume the previous conversation using its UUID.
6. Update settings and verify the values remain after a restart.

For a live Wazuh walkthrough, use the frontend sequence: login → configure Wazuh → test connection → refresh schema → ask an investigation question → inspect tool activity → generate report → export → reopen session → logout. A 401 means the token is missing/expired; a connection error means the backend cannot reach the configured Wazuh/Elasticsearch endpoint; a schema error means the configured index or API credentials need review.
