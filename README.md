# Vanguard AI

Vanguard AI is a Next.js foundation for a conversational SIEM investigation assistant. Phase 1 and Phase 2 intentionally contain UI-only mock data: there is no authentication, AI provider, Elasticsearch, Wazuh, or backend API connection.

The Sprint 2 backend foundation lives in [backend/](C:/Users/adity/OneDrive/Documents/Vanguard%20AI/backend). It provides the FastAPI application factory, typed API contracts, request-scoped services, future integration client seams, configuration, middleware, and backend documentation. It intentionally performs no external calls.

## Structure

- `app/` — route entry points and global layout for the four requested routes.
- `components/` — reusable UI building blocks and feature composition.
- `data/` — realistic mock data and design-driven content kept outside components.
- `features/` — reserved for future domain modules such as investigations and reports.
- `hooks/` — client-side interaction state, currently prompt input state.
- `lib/` — shared utilities and future API/client factories.
- `types/` — shared TypeScript contracts for UI and future service boundaries.
- `resources/` — synchronized Stitch style tokens.
- `.stitch/` — downloaded Stitch source artifacts, screenshots, and project metadata.

## Future integration seam

The UI currently consumes typed data from `data/mockData.ts`. A later FastAPI client can replace those imports behind feature-level service functions in `services/` without changing presentational components. The intended flow is Next.js UI → typed FastAPI client → agent orchestration → Elasticsearch/Wazuh adapters. Authentication, secrets, query execution, and AI behavior remain future milestones.

## Remaining milestones

1. Add FastAPI service and typed request/response contracts.
2. Add secure connection configuration and authentication.
3. Add Gemini/OpenAI Agents orchestration with schema-aware query generation.
4. Add Elasticsearch and Wazuh adapters with read-only permissions.
5. Replace mock data with API state, loading/error/empty states, and persistence.
6. Add PostgreSQL for saved investigations and reports.
7. Add report export, observability, automated tests, CI, and deployment configuration.
