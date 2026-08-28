import pytest
from httpx import AsyncClient, ASGITransport
from testcontainers.core.container import DockerContainer
from testcontainers.core.waiting_utils import wait_for_logs

from app.main import app
from app.core.dependencies import get_routing_client
from app.services.routing.graphhopper_client import GraphHopperClient

GRAPHHOPPER_DATA_DIR = "/absolute/path/to/vayu/infra/graphhopper"  # see note below


@pytest.fixture(scope="module")
def graphhopper_container():
    container = (
        DockerContainer("israelhikingmap/graphhopper:latest")
        .with_volume_mapping(GRAPHHOPPER_DATA_DIR, "/data")
        .with_exposed_ports(8989)
        .with_command("-c /data/config.yml --host 0.0.0.0")
    )
    with container as gh:
        wait_for_logs(gh, "started", timeout=120)
        host = gh.get_container_host_ip()
        port = gh.get_exposed_port(8989)
        yield f"http://{host}:{port}"


@pytest.fixture
def client_with_real_routing(graphhopper_container):
    real_client = GraphHopperClient(base_url=graphhopper_container)
    app.dependency_overrides[get_routing_client] = lambda: real_client
    yield app
    app.dependency_overrides.clear()


@pytest.mark.integration
@pytest.mark.asyncio
async def test_compute_route_real_graphhopper_round_trip(client_with_real_routing):
    transport = ASGITransport(app=client_with_real_routing)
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
    route = body["routes"][0]

    assert route["distance_m"] > 0
    assert route["duration_s"] > 0
    assert len(route["geometry"]) >= 2
    # sanity check geometry is actually lat/lon in Chennai, not swapped
    for point in route["geometry"]:
        assert 12.5 < point["lat"] < 13.5
        assert 79.5 < point["lon"] < 80.5