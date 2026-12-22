from typing import Literal

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.services import item_service

router = APIRouter(prefix="/items", tags=["Items"])


@router.post("/lost", response_model=schemas.ItemResponse, status_code=status.HTTP_201_CREATED)
def report_lost_item(item_data: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Report a personal item that was lost on campus."""
    return item_service.create_item(db, item_data, report_type="lost")


@router.post("/found", response_model=schemas.ItemResponse, status_code=status.HTTP_201_CREATED)
def report_found_item(item_data: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Report an item that was found on campus."""
    return item_service.create_item(db, item_data, report_type="found")


@router.get("", response_model=list[schemas.ItemResponse])
def get_all_items(
    report_type: Literal["lost", "found"] | None = Query(default=None),
    status_filter: Literal["lost", "found", "claimed", "returned"] | None = Query(
        default=None, alias="status"
    ),
    db: Session = Depends(get_db),
):
    """Retrieve all reported items (optionally filtered by `report_type` or `status`)."""
    return item_service.get_all_items(db, report_type=report_type, status_filter=status_filter)


# IMPORTANT: `/search` MUST come before `/{item_id}`, otherwise FastAPI tries to
# parse the word "search" as an integer `item_id` and fails with 422.
@router.get("/search", response_model=list[schemas.ItemResponse])
def search_items(
    category: str | None = Query(default=None, description="Filter by item category (partial match)"),
    name: str | None = Query(default=None, description="Filter by item name (partial match)"),
    location: str | None = Query(default=None, description="Filter by campus location (partial match)"),
    db: Session = Depends(get_db),
):
    """Search lost and found items by category, name, and/or location."""
    return item_service.search_items(db, category=category, name=name, location=location)


@router.get("/{item_id}", response_model=schemas.ItemResponse)
def get_item_by_id(
    item_id: int = Path(..., gt=0, description="Positive integer ID of the item"),
    db: Session = Depends(get_db),
):
    """Retrieve a single item by its ID."""
    return item_service.get_item_by_id(db, item_id)


@router.put("/{item_id}", response_model=schemas.ItemResponse)
def update_item(
    item_data: schemas.ItemUpdate,
    item_id: int = Path(..., gt=0, description="Positive integer ID of the item"),
    db: Session = Depends(get_db),
):
    """Update an item's details or status."""
    return item_service.update_item(db, item_id, item_data)


@router.delete("/{item_id}")
def delete_item(
    item_id: int = Path(..., gt=0, description="Positive integer ID of the item"),
    db: Session = Depends(get_db),
):
    """Delete an item record by its ID."""
    return item_service.delete_item(db, item_id)
