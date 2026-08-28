"""
Shared FastAPI dependencies: DB session, Redis client, GraphHopper client.
Kept separate from security.py so routers only import what they need.
"""
from collections.abc import AsyncGenerator

from app.db.session import async_session

from app.services.routing.graphhopper_client import GraphHopperClient, GraphHopperClientProtocol


def get_routing_client() -> GraphHopperClientProtocol:
    return GraphHopperClient()

async def get_db() -> AsyncGenerator:
    async with async_session() as session:
        yield session
