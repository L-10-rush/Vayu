
"""
Thin async HTTP client around a self-hosted GraphHopper instance.
Sprint 1: calls the stock /route endpoint (fastest).
Sprint 6: passes a `custom_model` payload (GraphHopper's flex/custom
weighting API) built by routing_service.build_aqi_custom_model().
"""
from typing import Protocol

import httpx

from app.core.config import settings
from app.schemas.routing import Coordinate, RouteResult


class GraphHopperClientProtocol(Protocol):
    async def route(
        self,
        origin: Coordinate,
        destination: Coordinate,
        profile: str = "foot",
        custom_model: dict | None = None,
    ) -> RouteResult: ...


class GraphHopperClient:
    """Real client — talks to a live GraphHopper instance over HTTP."""

    def __init__(
        self,
        base_url: str = settings.GRAPHHOPPER_BASE_URL,
        http_client: httpx.AsyncClient | None = None,
    ):
        self.base_url = base_url.rstrip("/")
        self._client = http_client or httpx.AsyncClient(timeout=10.0)
    # TODO: POST /route with points + optional custom_model, return parsed response
            
    async def route(
        self,
        origin: Coordinate,
        destination: Coordinate,
        profile: str = "foot",
        custom_model: dict | None = None,
    ) -> RouteResult:
        params = {
            "point": [f"{origin.lat},{origin.lon}", f"{destination.lat},{destination.lon}"],
            "profile": profile,
            "points_encoded": "false",
            "instructions": "false",
        }

        try:
            if custom_model is not None:
                # custom_model requires POST per GraphHopper's flex API
                response = await self._client.post(
                    f"{self.base_url}/route",
                    params=params,
                    json={"custom_model": custom_model},
                )
            else:
                response = await self._client.get(f"{self.base_url}/route", params=params)
            response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            raise GraphHopperRouteError(
                f"GraphHopper returned {exc.response.status_code}: {exc.response.text}"
            ) from exc
        except httpx.RequestError as exc:
            raise GraphHopperRouteError(f"Could not reach GraphHopper: {exc}") from exc

        return self._parse_response(response.json())

    @staticmethod
    def _parse_response(data: dict) -> RouteResult:
        paths = data.get("paths")
        if not paths:
            raise GraphHopperRouteError(f"No paths in GraphHopper response: {data}")

        path = paths[0]
        coords = path["points"]["coordinates"]  # [[lon, lat], ...] — GeoJSON order

        geometry = [Coordinate(lat=lat, lon=lon) for lon, lat in coords]

        return RouteResult(
            geometry=geometry,
            distance_m=path["distance"],
            duration_s=path["time"] / 1000,  # GraphHopper returns ms
        )


class GraphHopperRouteError(Exception):
    """Raised when GraphHopper is unreachable or returns an error/empty route."""