"""
Database Connection and Session Management
Implements async database operations with connection pooling.

Complexity Analysis:
- Connection Pool: O(1) access time
- Session creation: O(1)
- Trade-off: Memory for connection pool vs connection setup time
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import get_settings
from contextlib import asynccontextmanager
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

# Create async engine with connection pooling for performance
# Pool size trade-off: More connections = better concurrency but higher memory usage
# SQLite doesn't support pooling parameters
if 'sqlite' in settings.database_url:
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
    )
else:
    engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_pre_ping=True,  # Verify connections before using
        pool_size=20,  # Maximum concurrent connections
        max_overflow=10,  # Additional connections when pool is exhausted
    )

# Session factory for creating database sessions
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)

# Base class for all ORM models
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Dependency injection for database sessions
    
    Yields:
        AsyncSession: Database session
        
    Complexity: O(1) - Session from pool
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception as e:
            await session.rollback()
            logger.error(f"Database error: {str(e)}")
            raise
        finally:
            await session.close()


async def init_db():
    """
    Initialize database tables
    
    Complexity: O(n) where n = number of tables
    """
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Database initialization failed: {str(e)}")
        raise


async def close_db():
    """
    Close all database connections
    
    Handles graceful shutdown, ensuring no data loss
    """
    await engine.dispose()
    logger.info("Database connections closed")
