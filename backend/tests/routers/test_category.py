import pytest
import pytest_asyncio
from fastapi import FastAPI
from httpx import AsyncClient, ASGITransport
from unittest.mock import AsyncMock

from backend.routers import category
from backend.dependencies.category import CategoryServiceType

# Mark all tests as async
pytestmark = pytest.mark.asyncio

# -------------------------
# Mock Service Fixture
# -------------------------

@pytest.fixture
def mock_service():
    service = AsyncMock()
    # Mock all methods that your routes call:
    service.get_all_categories.return_value = [
        {"id": 1, "name": "Books", "color": "blue"},
        {"id": 2, "name": "Music", "color": "red"},
    ]
    service.get_category_by_id.side_effect = lambda cid: (
        {"id": cid, "name": "Books", "color": "blue"} if cid == 1 else None
    )
    service.create_category.return_value = 3
    service.update_category.return_value = "Category updated"
    service.delete_category.return_value = "Category deleted"
    return service

# -------------------------
# FastAPI App Fixture
# -------------------------

@pytest.fixture
def app(mock_service):
    app = FastAPI()
    app.include_router(category.router, prefix="/categories")

    # Override dependency with the mocked service instance
    app.dependency_overrides[CategoryServiceType] = lambda: mock_service

    return app

# -------------------------
# Async HTTPX Client Fixture (with ASGITransport)
# -------------------------

@pytest_asyncio.fixture
async def async_client(app: FastAPI):
    transport = ASGITransport(app=app, raise_app_exceptions=True)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

# -------------------------
# Test Cases
# -------------------------

async def test_get_categories(async_client):
    res = await async_client.get("/categories/")
    assert res.status_code == 200
    assert res.json() == [
        {"id": 1, "name": "Books", "color": "blue"},
        {"id": 2, "name": "Music", "color": "red"},
    ]

async def test_create_category(async_client):
    payload = {"name": "Games", "color": "green"}
    res = await async_client.post("/categories/", json=payload)
    assert res.status_code == 200
    assert res.json() == {"id": 3}

async def test_get_category_by_id_success(async_client):
    res = await async_client.get("/categories/1")
    assert res.status_code == 200
    assert res.json() == {"id": 1, "name": "Books", "color": "blue"}

async def test_get_category_by_id_not_found(async_client):
    res = await async_client.get("/categories/999")
    assert res.status_code == 404
    assert res.json() == {"detail": "Category not found"}

async def test_update_category_success(async_client):
    payload = {"name": "Updated", "color": "orange"}
    res = await async_client.put("/categories/1", json=payload)
    assert res.status_code == 200
    assert res.json() == {"detail": "Category updated"}

async def test_update_category_not_found(async_client):
    payload = {"name": "Updated", "color": "orange"}
    res = await async_client.put("/categories/999", json=payload)
    assert res.status_code == 404
    assert res.json() == {"detail": "Category not found"}

async def test_delete_category_success(async_client):
    res = await async_client.delete("/categories/1")
    assert res.status_code == 200
    assert res.json() == {"detail": "Category deleted"}

async def test_delete_category_not_found(async_client):
    res = await async_client.delete("/categories/999")
    assert res.status_code == 404
    assert res.json() == {"detail": "Category not found"}
