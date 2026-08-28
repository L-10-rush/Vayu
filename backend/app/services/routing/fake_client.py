"""
In-memory fake for tests and Flutter-side development without a live
GraphHopper instance. Swapped in via dependency override.
"""
from app.schemas.routing import Coordinate, RouteResult


class FakeGraphHopperClient:
    async def route(
        self,
        origin: Coordinate,
        destination: Coordinate,
        profile: str = "foot",
        custom_model: dict | None = None,
    ) -> RouteResult:
        return RouteResult(
            geometry=[origin, destination],
            distance_m=1200.0,
            duration_s=600.0,
        )