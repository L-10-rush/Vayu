"""
Async SQLAlchemy engine/session bound to Supabase Postgres.
DATABASE_URL should use the asyncpg driver and Supabase's pooled
connection string (port 6543) for serverless-friendly pooling.
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)
async_session = async_sessionmaker(engine, expire_on_commit=False)
