# Vayu — API Routing & Database Architecture

**Status:** Sprint 0 (contract-first)
**Scope:** Backend API surface + data layer for the fastest-vs-cleanest routing feature, city-level validation (Chennai), India-first.

Stack recap: Flutter (flutter_map + Riverpod) → FastAPI → GraphHopper (custom weighting) → PostgreSQL/PostGIS/TimescaleDB (Supabase) + Redis (Upstash), fed by a satellite AOD-based PM2.5 model (Sentinel-5P + MODIS via Google Earth Engine, ground-truthed against OpenAQ/CPCB, Open-Meteo for met features).

---

## 1. System Data Flow

```
                    ┌─────────────────┐
   Celery beat ───▶ │  Data Ingestion  │  OpenAQ / CPCB / Open-Meteo / GEE (Sentinel-5P, MODIS)
   (scheduled)      └────────┬─────────┘
                              │ raw readings + AOD rasters
                              ▼
                    ┌─────────────────┐
                    │   ml-pipeline    │  feature engineering → train/predict
                    │  (offline batch) │  (GroupKFold spatial CV, Optuna)
                    └────────┬─────────┘
                              │ writes
                              ▼
        ┌─────────────────────────────────────┐
        │        PostgreSQL (Supabase)         │
        │  PostGIS (spatial) + TimescaleDB     │
        │  aqi_readings, aqi_predictions,      │
        │  stations, routes, model_versions    │
        └───────────────┬───────────────────────┘
                         │ read/write
                         ▼
        ┌─────────────────────────────────────┐
        │           FastAPI (app/)             │◀──── Redis (Upstash) cache
        │  /routes  /aqi  /users  /predictions │
        └───────────────┬───────────────────────┘
                         │ custom weighting request
                         ▼
        ┌─────────────────────────────────────┐
        │            GraphHopper               │
        │  fastest = default weighting         │
        │  cleanest = AQI-penalized custom      │
        │             weighting (flex API)      │
        └───────────────┬───────────────────────┘
                         │ route geometry + stats
                         ▼
                 Flutter (flutter_map)
```

Ground truth (`aqi_readings`) and predictions (`aqi_predictions`) are kept as **separate tables**, not merged — the read path (`aqi_service`) decides per-request which to prefer (measured wins when a station is close enough; otherwise fall back to the predicted grid). This keeps the ML pipeline free to iterate on `model_versions` without touching ingestion code.

---

## 2. API Routing

Base path: **`/api/v1`**. FastAPI `APIRouter` per domain, all included from `app/api/v1/router.py` — new domains never touch `main.py`.

Auth: Supabase Auth issues the JWT (Flutter talks to Supabase directly for login/signup); FastAPI only **verifies** it via `get_current_user` (JWKS check) — there's no `/auth` router. Route computation and AQI reads work anonymously (`get_optional_user`) since a runner should be able to check a route before signing up; saving history requires auth.

### `/routes` — the core feature

| Method | Path | Auth | Description |
|---|---|---|---|
| `POST` | `/routes/compute` | optional | Body: origin, destination, `optimize_for` (`fastest`\|`cleanest`\|`balanced`), mode, optional `depart_at`. Returns one or more route options with geometry, distance, duration, and `avg_aqi_exposure`. |
| `GET` | `/routes/{route_id}` | optional | Fetch a previously computed/saved route. |
| `POST` | `/routes/{route_id}/save` | required | Persist to the user's history (`is_saved=true`). |
| `DELETE` | `/routes/{route_id}` | required | Remove a saved route. |
| `GET` | `/users/me/routes` | required | Route history (listed under `/users` since it's user-scoped). |

**Sprint mapping:** Sprint 1 ships `fastest` only (pure GraphHopper). Sprint 6 adds `cleanest`/`balanced`, which requires `aqi_predictions` coverage (Sprint 4) to build the custom weighting model.

### `/aqi` — read path for map + route context

| Method | Path | Description |
|---|---|---|
| `GET` | `/aqi/current?lat&lon&radius_m` | Nearest-station reading, or interpolated value if no station is close enough. |
| `GET` | `/aqi/grid?min_lat&min_lon&max_lat&max_lon` | Gridded (H3 cell) current/predicted AQI for the map overlay layer. Redis-cached — this is the highest-traffic endpoint. |
| `GET` | `/aqi/forecast?lat&lon&hours` | Predicted AQI at a point across a time horizon (for "leave now vs. in an hour" framing). |
| `GET` | `/aqi/stations?city` | List monitoring stations. |
| `GET` | `/aqi/stations/{id}/history?hours` | Time-series for a station (backs a detail chart). |

### `/users` — profile & preferences

| Method | Path | Description |
|---|---|---|
| `GET` / `PATCH` | `/users/me` | Profile: display name, home city, `pollution_sensitivity`, unit preference. |
| `DELETE` | `/users/me` | Account deletion. |

### `/predictions` and `/ingestion` — internal/admin

Not exposed to the mobile app. `/predictions` inspects model versions and can manually trigger an inference run; `/ingestion` manually triggers the same jobs Celery beat runs on a schedule, and exposes `ingestion_log` for debugging a failed pull. Both should sit behind an admin-role check once auth roles exist — Sprint 0 leaves them open behind network-level restriction only.

### `/health`

`GET /health` (liveness) and `GET /health/ready` (DB/Redis/GraphHopper connectivity) — used by container orchestration and the Sprint 0 smoke test.

---

## 3. Database Architecture

**Engine:** PostgreSQL via Supabase, with **PostGIS** (spatial) and **TimescaleDB** (time-series) extensions. Two different "shapes" of data live here and get different treatment:

- **Spatial** (stations, routes) → PostGIS geometry columns + GiST indexes.
- **Time-series** (AQI readings, predictions) → TimescaleDB hypertables, partitioned by time, with continuous aggregates for fast rollups.

Grid cells for predictions use **H3** (hexagonal hierarchical index) rather than a raw lat/lon grid or geohash — hexagons have uniform neighbor distance, which matters when a routing edge needs to look up "what's the AQI immediately around this point," and H3 indexes are cheap to join against on the ingestion side (satellite pixels resample cleanly to H3).

### Schema

```sql
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS timescaledb;

-- 1:1 extension of Supabase auth.users
CREATE TABLE profiles (
    id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    display_name TEXT,
    home_city TEXT,
    pollution_sensitivity TEXT DEFAULT 'normal',   -- low | normal | high
    preferred_units TEXT DEFAULT 'metric',
    created_at TIMESTAMPTZ DEFAULT now()
);

-- Ground-truth monitoring stations (OpenAQ + CPCB)
CREATE TABLE stations (
    id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,           -- 'openaq' | 'cpcb'
    external_id TEXT NOT NULL,
    name TEXT,
    city TEXT,
    geom GEOMETRY(Point, 4326) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (source, external_id)
);
CREATE INDEX idx_stations_geom ON stations USING GIST (geom);
CREATE INDEX idx_stations_city ON stations (city);

-- Ground-truth readings — TimescaleDB hypertable
CREATE TABLE aqi_readings (
    time TIMESTAMPTZ NOT NULL,
    station_id INT REFERENCES stations(id),
    pm25 REAL, pm10 REAL, no2 REAL, o3 REAL,
    aqi_value INT,
    source TEXT,
    PRIMARY KEY (time, station_id)
);
SELECT create_hypertable('aqi_readings', 'time');
CREATE INDEX idx_aqi_readings_station_time ON aqi_readings (station_id, time DESC);

-- Model experiment tracking
CREATE TABLE model_versions (
    id SERIAL PRIMARY KEY,
    version_tag TEXT UNIQUE NOT NULL,
    trained_at TIMESTAMPTZ,
    r2_score REAL,
    mae REAL,
    feature_set JSONB,
    is_active BOOLEAN DEFAULT false
);

-- Satellite/ML-derived gridded predictions — TimescaleDB hypertable
CREATE TABLE aqi_predictions (
    time TIMESTAMPTZ NOT NULL,
    h3_cell TEXT NOT NULL,               -- resolution ~9, ≈174m edge
    geom GEOMETRY(Point, 4326) NOT NULL, -- cell centroid, for GiST bbox/radius queries
    pm25_predicted REAL,
    aqi_predicted INT,
    confidence REAL,
    model_version_id INT REFERENCES model_versions(id),
    PRIMARY KEY (time, h3_cell)
);
SELECT create_hypertable('aqi_predictions', 'time');
CREATE INDEX idx_aqi_pred_geom ON aqi_predictions USING GIST (geom);
CREATE INDEX idx_aqi_pred_h3 ON aqi_predictions (h3_cell, time DESC);

-- Computed / saved routes
CREATE TABLE routes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
    route_type TEXT NOT NULL,            -- fastest | cleanest | balanced
    start_geom GEOMETRY(Point, 4326) NOT NULL,
    end_geom GEOMETRY(Point, 4326) NOT NULL,
    geometry GEOMETRY(LineString, 4326) NOT NULL,
    distance_m REAL,
    duration_s REAL,
    avg_aqi_exposure REAL,
    is_saved BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX idx_routes_geom ON routes USING GIST (geometry);
CREATE INDEX idx_routes_user ON routes (user_id, created_at DESC);

-- Ingestion audit trail
CREATE TABLE ingestion_log (
    id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,   -- sentinel5p | modis | openaq | cpcb | open_meteo
    run_started_at TIMESTAMPTZ,
    run_completed_at TIMESTAMPTZ,
    status TEXT,             -- success | failed | partial
    records_processed INT,
    error_message TEXT
);

-- Continuous aggregate: hourly PM2.5 per station, for fast history charts
CREATE MATERIALIZED VIEW aqi_readings_hourly
WITH (timescaledb.continuous) AS
SELECT station_id, time_bucket('1 hour', time) AS bucket,
       avg(pm25) AS avg_pm25, avg(aqi_value) AS avg_aqi
FROM aqi_readings GROUP BY station_id, bucket;
```

The full runnable version lives at `infra/supabase/migrations/0001_init.sql`; SQLAlchemy models mirroring it are under `backend/app/db/models/`.

### Retention & compression (TimescaleDB)

Not applied yet in Sprint 0 (nothing to compress), but the plan: compress `aqi_readings`/`aqi_predictions` chunks older than 7 days, and drop raw chunks older than 12 months once `aqi_readings_hourly` aggregates cover that history — add via `add_compression_policy` / `add_retention_policy` once real data volume exists.

### Why not a vector DB here

Nearest-station and grid-cell lookups are genuine spatial nearest-neighbor problems — PostGIS's GiST indexes are purpose-built for that and integrate with the same transactional store as everything else. A vector DB (e.g. Qdrant) stays on the roadmap only for a possible future *embedding similarity* feature (e.g. "runs with a similar air-quality profile to this one"), which is a different problem (semantic similarity, not geographic distance) — the two shouldn't be conflated.

---

## 4. Caching (Redis / Upstash)

| Key pattern | TTL | Purpose |
|---|---|---|
| `aqi:grid:{min_lat}:{min_lon}:{max_lat}:{max_lon}` | 15 min | Map overlay grid — highest-traffic read, cache first. |
| `aqi:station:{station_id}:latest` | 10 min | Single-station current reading. |
| `route:compute:{hash(request)}` | 5 min | Identical route requests (same OD pair + optimize_for) within a short window. |
| `ratelimit:{user_or_ip}:{window}` | rolling | Basic abuse protection on `/routes/compute` (GraphHopper calls aren't free). |

Cache-aside pattern throughout: `aqi_service` / `routing_service` check Redis first, fall through to Postgres, write back on miss.

---

## 5. GraphHopper Integration

Two weighting strategies against the same self-hosted GraphHopper instance:

- **`fastest`** — GraphHopper's default `foot`/`bike` profile, unmodified. Ships in Sprint 1.
- **`cleanest` / `balanced`** — a runtime **custom weighting model** (GraphHopper's flex/custom-model API — no graph rebuild needed) built per-request from the current `aqi_predictions` grid: edges passing through high-PM2.5 H3 cells get a priority/speed penalty proportional to pollution level, so the shortest-path search naturally prefers cleaner streets. `balanced` blends the AQI penalty with a smaller weight than `cleanest`. This is Sprint 6 work — it's gated on Sprint 4 (validated model) because the custom model needs trustworthy grid coverage to be worth building.

---

## 6. Repo Layout (matches the scaffold in this delivery)

```
vayu/
├── contracts/openapi.yaml        # Sprint 0 contract — build against this before real integration
├── docs/ARCHITECTURE.md          # this file
├── backend/                      # FastAPI
│   └── app/{api,core,db,schemas,services,tasks}
├── ml-pipeline/                  # satellite ingestion → features → training → evaluation
├── mobile/                       # Flutter (flutter_map + Riverpod), feature-first folders
└── infra/                        # docker-compose, Supabase migrations, GraphHopper config
```

See each folder's own README/docstrings for what belongs where — the goal is that Flutter, FastAPI, and ml-pipeline can all be built and tested in parallel against `contracts/openapi.yaml` using mocks/fixtures, per the contract-first plan.
