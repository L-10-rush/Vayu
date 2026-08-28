"""
Orchestrates route computation: pulls AQI context, builds a GraphHopper
custom weighting model for 'cleanest'/'balanced' requests, calls
GraphHopperClient, and annotates the result with avg_aqi_exposure.
"""
from app.schemas.route import RouteComputeRequest, RouteComputeResponse


async def compute(payload: RouteComputeRequest) -> RouteComputeResponse:
    # TODO (Sprint 1): fastest-only path via GraphHopperClient.route()
    # TODO (Sprint 6): fetch aqi_service.grid_for_bbox(), build custom_model
    #                  that penalizes edges crossing high-PM2.5 H3 cells
    raise NotImplementedError


def build_aqi_custom_model(aqi_grid: list[dict]) -> dict:
    """
    Translates gridded AQI values into a GraphHopper custom_model:
    area rules that multiply edge speed/priority down inside high-AQI
    H3 cells, so the routing engine naturally prefers cleaner paths.
    """
    raise NotImplementedError
