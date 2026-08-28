-- Sprint 0: initial schema. Run via Supabase migrations or the
-- docker-compose postgres init-scripts mount.

CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS profiles (
    id UUID PRIMARY KEY,
    display_name TEXT,
    home_city TEXT,
    pollution_sensitivity TEXT DEFAULT 'normal',
    preferred_units TEXT DEFAULT 'metric',
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS stations (
    id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    external_id TEXT NOT NULL,
    name TEXT,
    city TEXT,
    geom GEOMETRY(Point, 4326) NOT NULL,
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (source, external_id)
);
CREATE INDEX IF NOT EXISTS idx_stations_geom ON stations USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_stations_city ON stations (city);

CREATE TABLE IF NOT EXISTS model_versions (
    id SERIAL PRIMARY KEY,
    version_tag TEXT UNIQUE NOT NULL,
    trained_at TIMESTAMPTZ,
    r2_score REAL,
    mae REAL,
    feature_set JSONB,
    is_active BOOLEAN DEFAULT false
);

CREATE TABLE IF NOT EXISTS aqi_readings (
    time TIMESTAMPTZ NOT NULL,
    station_id INT REFERENCES stations(id),
    pm25 REAL,
    pm10 REAL,
    no2 REAL,
    o3 REAL,
    aqi_value INT,
    source TEXT,
    PRIMARY KEY (time, station_id)
);
SELECT create_hypertable('aqi_readings', 'time', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_aqi_readings_station_time ON aqi_readings (station_id, time DESC);

CREATE TABLE IF NOT EXISTS aqi_predictions (
    time TIMESTAMPTZ NOT NULL,
    h3_cell TEXT NOT NULL,
    geom GEOMETRY(Point, 4326) NOT NULL,
    pm25_predicted REAL,
    aqi_predicted INT,
    confidence REAL,
    model_version_id INT REFERENCES model_versions(id),
    PRIMARY KEY (time, h3_cell)
);
SELECT create_hypertable('aqi_predictions', 'time', if_not_exists => TRUE);
CREATE INDEX IF NOT EXISTS idx_aqi_pred_geom ON aqi_predictions USING GIST (geom);
CREATE INDEX IF NOT EXISTS idx_aqi_pred_h3 ON aqi_predictions (h3_cell, time DESC);

CREATE TABLE IF NOT EXISTS routes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES profiles(id) ON DELETE SET NULL,
    route_type TEXT NOT NULL,
    start_geom GEOMETRY(Point, 4326) NOT NULL,
    end_geom GEOMETRY(Point, 4326) NOT NULL,
    geometry GEOMETRY(LineString, 4326) NOT NULL,
    distance_m REAL,
    duration_s REAL,
    avg_aqi_exposure REAL,
    is_saved BOOLEAN DEFAULT false,
    created_at TIMESTAMPTZ DEFAULT now()
);
CREATE INDEX IF NOT EXISTS idx_routes_geom ON routes USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_routes_user ON routes (user_id, created_at DESC);

CREATE TABLE IF NOT EXISTS ingestion_log (
    id SERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    run_started_at TIMESTAMPTZ,
    run_completed_at TIMESTAMPTZ,
    status TEXT,
    records_processed INT,
    error_message TEXT
);

-- Continuous aggregate: hourly average PM2.5 per station, for fast history charts
CREATE MATERIALIZED VIEW IF NOT EXISTS aqi_readings_hourly
WITH (timescaledb.continuous) AS
SELECT station_id,
       time_bucket('1 hour', time) AS bucket,
       avg(pm25) AS avg_pm25,
       avg(aqi_value) AS avg_aqi
FROM aqi_readings
GROUP BY station_id, bucket;
