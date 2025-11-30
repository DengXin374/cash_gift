"""Database configuration and session management."""
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
    AsyncEngine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.pool import NullPool

from app.core.config import settings


def create_engine(database_url: str | None = None, pool_class=None) -> AsyncEngine:
    """Create async database engine.
    
    Args:
        database_url: Optional database URL override
        pool_class: Optional pool class (use NullPool for testing)
    
    Returns:
        AsyncEngine instance
    """
    url = database_url or settings.DATABASE_URL
    kwargs = {
        "echo": settings.DEBUG if hasattr(settings, 'DEBUG') else False,
        "future": True,
    }
    if pool_class:
        kwargs["poolclass"] = pool_class
    return create_async_engine(url, **kwargs)


# Create async engine
engine = create_engine()

# Create async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


class Base(DeclarativeBase):
    """Base class for all database models."""
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Dependency to get database session.
    
    Yields:
        AsyncSession: Database session for the request
    
    Note:
        Session is automatically committed on success,
        rolled back on exception, and closed after use.
    """
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def init_db() -> None:
    """Initialize database tables.
    
    Creates all tables defined in models.
    Should be called on application startup.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """Close database connections.
    
    Should be called on application shutdown.
    """
    await engine.dispose()
