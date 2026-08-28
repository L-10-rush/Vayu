"""Sprint 0 smoke test — proves the app boots and wiring is correct."""
from fastapi.testclient import TestClient

from app.main import app


def test_liveness():
    client = TestClient(app)
    resp = client.get("/api/v1/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}
