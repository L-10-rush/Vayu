"""
/api/v1/routes — the core "fastest vs cleanest" route computation.
Sprint 1: fastest only (pure GraphHopper). Sprint 6: cleanest via custom
weighting once AQI grid predictions exist (Sprint 4).
"""
from app.core.security import get_optional_user
from fastapi import APIRouter, Depends, HTTPException


from app.core.dependencies import get_routing_client
from app.services.routing.graphhopper_client import GraphHopperClientProtocol, GraphHopperRouteError
from app.schemas.routes import RouteComputeRequest, RouteComputeResponse, RouteOption

router = APIRouter(prefix="/routes", tags=["routes"])


@router.post("/compute", response_model=RouteComputeResponse)
async def compute_route(body: RouteComputeRequest,
                        routing_client: GraphHopperClientProtocol = Depends(get_routing_client),) -> RouteComputeResponse:
    """
    Computes one or more route options between origin and destination.
    optimize_for='fastest' -> GraphHopper default weighting.
    optimize_for='cleanest'/'balanced' -> custom weighting blended with
    live/predicted AQI (see services/routing_service.py).
    """
    # TODO: call routing_service.compute(payload)
    
    if body.optimize_for != "fastest":
        raise HTTPException(
            status_code=400,
            detail=f"optimize_for='{body.optimize_for}' is not available until Sprint 6; use 'fastest'.",
        )
    
    try:
        result = await routing_client.route(body.origin, body.destination, profile="foot")
    except GraphHopperRouteError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    
    option = RouteOption(
        route_type="fastest",
        geometry=result.geometry,
        distance_m=result.distance_m,
        duration_s=result.duration_s,
    )
    
    return RouteComputeResponse(routes=[option])


@router.get("/{route_id}", response_model=RouteComputeResponse)
async def get_route(route_id: str):
    # TODO: fetch from `routes` table
    raise NotImplementedError


@router.post("/{route_id}/save")
async def save_route(route_id: str, user=Depends(get_optional_user)):
    # TODO: set is_saved=true, attach user_id (requires auth)
    raise NotImplementedError


@router.delete("/{route_id}")
async def delete_route(route_id: str, user=Depends(get_optional_user)):
    raise NotImplementedError
