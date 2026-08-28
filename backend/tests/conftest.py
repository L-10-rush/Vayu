"""
Shared pytest fixtures. Uses testcontainers to spin up a throwaway
Postgres+PostGIS+TimescaleDB container so tests never touch Supabase.
"""
import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app
from app.core.dependencies import get_routing_client
from app.services.routing.fake_client import FakeGraphHopperClient


@pytest.fixture
def fake_routing_client():
    return FakeGraphHopperClient()


@pytest.fixture
def client_with_fake_routing(fake_routing_client):
    app.dependency_overrides[get_routing_client] = lambda: fake_routing_client
    yield app
    app.dependency_overrides.clear()


@pytest.fixture(scope="session")
def db_url():
    # TODO: testcontainers.postgres.PostgresContainer with a postgis/timescaledb image
    raise NotImplementedError
