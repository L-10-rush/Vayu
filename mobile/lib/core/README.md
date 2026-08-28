# core/
App-wide concerns that don't belong to a single feature:
- API client (talks to FastAPI /api/v1, generated/typed from contracts/openapi.yaml)
- Riverpod providers for app-level state (auth session, theme)
- Router (go_router) config
- Constants (map tile URLs, API base URL per environment)
