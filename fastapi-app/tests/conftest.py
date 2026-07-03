import pytest
import pytest_asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from sqlalchemy.pool import StaticPool
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker

from app.main import app
from app.database.db import Base, get_db
from app.database.async_db import get_async_db
from app.dependencies import get_db as deps_get_db, get_async_db as deps_get_async_db

import os

TEST_DB_PATH = os.path.join(os.path.dirname(__file__), "_test.db")
TEST_DB_URL = f"sqlite:///{TEST_DB_PATH}"
TEST_ASYNC_DB_URL = f"sqlite+aiosqlite:///{TEST_DB_PATH}"

# Sync and async test engines point at the SAME file so data created through one
# (e.g. a user created via the sync /api/users endpoint) is visible to the other
# (e.g. an async task creation that needs to look that user up).
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine)

async_engine = create_async_engine(TEST_ASYNC_DB_URL, connect_args={"check_same_thread": False})
TestingAsyncSessionLocal = async_sessionmaker(bind=async_engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="function", autouse=True)
def setup_db():
    from app.models import user, project, task, comment, tag  # noqa: F401
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)
    Base.metadata.create_all(bind=engine)
    yield
    engine.dispose()
    try:
        import asyncio
        asyncio.run(async_engine.dispose())
    except RuntimeError:
        pass  # event loop already closed/running elsewhere; best-effort cleanup
    if os.path.exists(TEST_DB_PATH):
        os.remove(TEST_DB_PATH)


@pytest_asyncio.fixture(scope="function")
async def setup_async_db():
    # Tables already created by setup_db (autouse) against the same file.
    yield


def _override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


async def _override_get_async_db():
    async with TestingAsyncSessionLocal() as session:
        yield session


app.dependency_overrides[get_db] = _override_get_db
app.dependency_overrides[deps_get_db] = _override_get_db
app.dependency_overrides[get_async_db] = _override_get_async_db
app.dependency_overrides[deps_get_async_db] = _override_get_async_db


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def db_session():
    session = TestingSessionLocal()
    yield session
    session.close()
