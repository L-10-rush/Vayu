import pytest
from httpx import AsyncClient, ASGITransport


@pytest.mark.asyncio
async def test_compute_route_returns_valid_shape(client_with_fake_routing):
    transport = ASGITransport(app=client_with_fake_routing)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/routes/compute",
            json={
                "origin": {"lat": 13.0827, "lon": 80.2707},
                "destination": {"lat": 13.0569, "lon": 80.2425},
                "mode": "run",
            },
        )

    assert response.status_code == 200
    body = response.json()

    assert "routes" in body
    assert len(body["routes"]) == 1

    route = body["routes"][0]
    assert route["route_type"] == "fastest"
    assert route["distance_m"] == 1200.0
    assert route["duration_s"] == 600.0
    assert len(route["geometry"]) == 2
    assert route["geometry"][0] == {"lat": 13.0827, "lon": 80.2707}
    assert route["geometry"][1] == {"lat": 13.0569, "lon": 80.2425}
    assert route["avg_aqi_exposure"] is None  # not populated until Sprint 6


@pytest.mark.asyncio
async def test_compute_route_rejects_unavailable_optimize_for(client_with_fake_routing):
    transport = ASGITransport(app=client_with_fake_routing)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post(
            "/api/v1/routes/compute",
            json={
                "origin": {"lat": 13.0827, "lon": 80.2707},
                "destination": {"lat": 13.0569, "lon": 80.2425},
                "optimize_for": "cleanest",
            },
        )

    assert response.status_code == 400
    assert "Sprint 6" in response.json()["detail"]


@pytest.mark.asyncio
async def test_compute_route_missing_fields_returns_422(client_with_fake_routing):
    transport = ASGITransport(app=client_with_fake_routing)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        response = await ac.post("/api/v1/routes/compute", json={"origin": {"lat": 13.0}})

    assert response.status_code == 422