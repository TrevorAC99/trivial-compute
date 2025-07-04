"""
category-service.py

FastAPI router module for managing categories.

Defines RESTful API endpoints for CRUD operations on categories,
leveraging the CategoryService via dependency injection.

Endpoints:
- GET /           : Retrieve all categories
- POST /          : Create a new category-service
- GET /{id}       : Retrieve a category-service by ID
- PUT /{id}       : Update a category-service by ID
- DELETE /{id}    : Delete a category-service by ID
"""

from fastapi import APIRouter, HTTPException, status
from typing import List, Dict
from ..dependencies.category import CategoryServiceType
from ..models.category import CategoryCreate, CategoryResponse, CategoryUpdate

router = APIRouter()

@router.get("/")
async def get_categories(
    service: CategoryServiceType
) -> List[CategoryResponse]:
    """
    Retrieve all categories.
    """
    categories = await service.get_all_categories()
    return [CategoryResponse(**cat) for cat in categories]


@router.post("/")
async def create_category(
    payload: CategoryCreate,
    service: CategoryServiceType
) -> Dict[str, int]:
    """
    Create a new category-service with name and color.
    """
    category_id = await service.create_category(payload.name, payload.color)
    return {"id": category_id}


@router.get("/{category_id}")
async def get_category_by_id(
    category_id: int,
    service: CategoryServiceType
) -> CategoryResponse:
    """
    Retrieve a single category-service by its ID.
    """
    category = await service.get_category_by_id(category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )
    return CategoryResponse(**category)


@router.put("/{category_id}")
async def update_category(
    category_id: int,
    payload: CategoryUpdate,
    service: CategoryServiceType
) -> Dict[str, str]:
    """
    Update category-service fields (name and/or color).
    """
    existing = await service.get_category_by_id(category_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    new_name = payload.name or existing["name"]
    new_color = payload.color or existing["color"]

    result = await service.update_category(category_id, new_name, new_color)
    return {"detail": result}


@router.delete("/{category_id}")
async def delete_category(
    category_id: int,
    service: CategoryServiceType
) -> Dict[str, str]:
    """
    Delete a category-service by its ID.
    """
    existing = await service.get_category_by_id(category_id)
    if not existing:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Category not found"
        )

    result = await service.delete_category(category_id)
    return {"detail": result}
