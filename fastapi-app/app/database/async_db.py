from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from app.config import get_settings

settings = get_settings()

# Async engines need an async-capable driver. For SQLite that's aiosqlite;
# for Postgres in production it would be asyncpg (postgresql+asyncpg://...).
_async_url = settings.database_url.replace("sqlite://", "sqlite+aiosqlite://")

async_engine = create_async_engine(_async_url, connect_args={"check_same_thread": False} if "sqlite" in _async_url else {})
AsyncSessionLocal = async_sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)


async def init_async_db():
    from app.database.db import Base
    from app.models import user, project, task, comment, tag  # noqa: F401
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def get_async_db():
    """Async FastAPI dependency: yields an AsyncSession per-request."""
    async with AsyncSessionLocal() as session:
        yield session
