"""
Database configuration and session management
Uses SQLAlchemy with async support for PostgreSQL
"""

from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from pydantic import BaseModel
import asyncio
from typing import AsyncGenerator

from app.core.config import settings

# Create async engine for database operations
engine = create_async_engine(
    settings.database_url.replace('postgresql://', 'postgresql+asyncpg://'),
    echo=settings.database_echo,
    pool_pre_ping=True,
    pool_recycle=300
)

# Create sync engine for migrations and initial setup
sync_engine = create_engine(
    settings.database_url,
    echo=settings.database_echo,
    pool_pre_ping=True,
    pool_recycle=300
)

# Create async session factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False
)

# Create sync session factory (for migrations)
SessionLocal = sessionmaker(
    bind=sync_engine,
    autocommit=False,
    autoflush=False
)

# Create declarative base for models
Base = declarative_base()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function for FastAPI to get database session
    Ensures proper session cleanup after request
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def create_tables():
    """
    Create all database tables
    Used during application startup
    """
    # Dynamically import the models module so that all model classes are
    # registered with SQLAlchemy’s Base before we attempt to create the tables.
    import importlib
    importlib.import_module("app.models.database")
    
    async with engine.begin() as conn:
        # Create all tables
        await conn.run_sync(Base.metadata.create_all)


async def drop_tables():
    """
    Drop all database tables
    Used for testing and development
    """
    import importlib
    importlib.import_module("app.models.database")
    
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


class DatabaseManager:
    """
    Database manager for handling connections and transactions
    """
    
    def __init__(self):
        self.engine = engine
        self.session_factory = AsyncSessionLocal
    
    async def health_check(self) -> bool:
        """
        Check database connectivity
        Returns True if database is accessible
        """
        try:
            async with self.session_factory() as session:
                result = await session.execute(text("SELECT 1"))
                value = result.scalar()  # ✅ Only extract the first column of the first row
                return value == 1
        except Exception as e:
            print(f"Database health check failed: {e}")
            return False

    async def get_session(self) -> AsyncSession:
        """
        Get a new database session
        Caller is responsible for closing the session
        """
        return self.session_factory()
    
    async def execute_raw_sql(self, sql: str, params: dict = None):
        """
        Execute raw SQL query
        Use with caution - prefer ORM methods when possible
        """
        async with self.session_factory() as session:
            result = await session.execute(sql, params or {})
            await session.commit()
            return result


# Create global database manager instance
db_manager = DatabaseManager()


def get_db_manager() -> DatabaseManager:
    """
    Get database manager instance
    Used for dependency injection in FastAPI
    """
    return db_manager


# Database utility functions
async def init_db():
    """
    Initialize database with tables and initial data
    """
    print("🔧 Initializing database...")
    
    try:
        # Create tables
        await create_tables()
        print("✅ Database tables created successfully")
        
        # You can add initial data seeding here if needed
        # await seed_initial_data()
        
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        raise


async def seed_initial_data():
    """
    Seed database with initial data
    Add any default data that should exist on first startup
    """
    async with AsyncSessionLocal() as session:
        try:
            # Add any initial data here
            # Example: create default chat session, etc.
            pass
        except Exception as e:
            print(f"⚠️ Data seeding warning: {e}")
            await session.rollback()
        else:
            await session.commit()


# Connection testing
async def test_db_connection():
    """
    Test database connection and print status
    """
    try:
        is_healthy = await db_manager.health_check()
        if is_healthy:
            print("✅ Database connection successful")
            return True
        else:
            print("❌ Database connection failed")
            return False
    except Exception as e:
        print(f"❌ Database connection error: {e}")
        return False

class BatchJobOut(BaseModel):
    id: int
    name: str
    status: str

    class Config:
        from_attributes = True  # replaces orm_mode in Pydantic v2



if __name__ == "__main__":
    # Test database connection when run directly
    import asyncio

    async def main():
        await init_db()
        await test_db_connection()

    asyncio.run(main())  # ✅ Only one asyncio.run()