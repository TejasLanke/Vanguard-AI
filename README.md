# Vanguard AI

Vanguard AI is a Next.js conversational SIEM investigation assistant. The frontend now authenticates against the FastAPI backend and submits persisted investigations, reports, settings, and session history through protected APIs.

The Sprint 2 backend foundation lives in [backend/](C:/Users/adity/OneDrive/Documents/Vanguard%20AI/backend). It provides the FastAPI application factory, typed API contracts, request-scoped services, future integration client seams, configuration, middleware, and backend documentation. It intentionally performs no external calls.

## Structure

- `app/` — route entry points and global layout for the four requested routes.
- `components/` — reusable UI building blocks and feature composition.
- `data/` — reserved for non-runtime design/content data; live investigation state comes from the backend.
- `features/` — reserved for future domain modules such as investigations and reports.
- `hooks/` — client-side interaction state, currently prompt input state.
- `lib/` — shared utilities and future API/client factories.
- `types/` — shared TypeScript contracts for UI and future service boundaries.
- `resources/` — synchronized Stitch style tokens.
- `.stitch/` — downloaded Stitch source artifacts, screenshots, and project metadata.

## Future integration seam

The UI sends authenticated prompts through `lib/api.ts` to the FastAPI chat endpoint. The backend flow is Next.js UI → FastAPI auth/database layer → agent orchestrator → tool registry → typed SIEM services → Elasticsearch/Wazuh, with persisted sessions and reports.

## Remaining milestones

1. Add FastAPI service and typed request/response contracts.
2. Add secure connection configuration and authentication.
3. Add Gemini/OpenAI Agents orchestration with schema-aware query generation.
4. Add Elasticsearch and Wazuh adapters with read-only permissions.
5. Add richer API state, loading/error/empty states, and persistence where later milestones require it.
6. Add observability, richer automated integration tests, and operational hardening.
7. Deployment, CI/CD, and cloud infrastructure remain future work.
## Sprint 6 MVP foundation

The backend now provides PostgreSQL persistence through async SQLAlchemy repositories, JWT authentication, hashed passwords, persistent conversations/reports/sessions/settings, and protected user-owned APIs. Deployment and containerization remain intentionally out of scope.
