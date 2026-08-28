# Vayu

Route optimization + real-time/predicted air quality for fitness runners —
"cleanest route" as a first-class alternative to fastest route. India-first
(Chennai as the initial validation city), architected for later national/
global expansion.

## Layout

| Path | What lives here |
|---|---|
| `contracts/` | `openapi.yaml` — the Sprint 0 contract Flutter, FastAPI, and the ML pipeline all build against |
| `backend/` | FastAPI service — routing orchestration, AQI read API, auth |
| `ml-pipeline/` | Satellite AOD ingestion, feature engineering, PM2.5 model training/inference |
| `mobile/` | Flutter app (flutter_map + Riverpod) |
| `infra/` | docker-compose for local dev, Supabase migration SQL, GraphHopper config |
| `docs/ARCHITECTURE.md` | Full API routing + database architecture reference |

## Sprint 0 checklist

- [x] Repo/folder structure scaffolded
- [x] `contracts/openapi.yaml` drafted (routes, aqi, users)
- [x] FastAPI skeleton boots (`GET /api/v1/health` passes)
- [x] SQLAlchemy models mirror `infra/supabase/migrations/0001_init.sql`
- [ ] Point `docker-compose.yml` GraphHopper service at a Chennai `.osm.pbf` extract
- [ ] Wire Supabase project + run `0001_init.sql`
- [ ] Wire Upstash Redis
- [ ] Stand up mocked/fixture responses for each `contracts/openapi.yaml` path so mobile/ML can build against them without a live backend

## Local dev

```bash
cd infra && docker compose up -d postgres redis graphhopper
cd ../backend && cp .env.example .env  # fill in values
pip install -r requirements.txt --break-system-packages
alembic upgrade head   # once migrations are authored via alembic revision --autogenerate
uvicorn app.main:app --reload
```

See `docs/ARCHITECTURE.md` for the full API routing and database design.
