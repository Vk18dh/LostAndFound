from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas


def create_item(db: Session, item_data: schemas.ItemCreate, report_type: str) -> models.Item:
    """Create a lost or found item after confirming the reporting user exists."""
    reporter = db.query(models.User).filter(models.User.id == item_data.reported_by_id).first()
    if not reporter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {item_data.reported_by_id} was not found.",
        )

    new_item = models.Item(
        name=item_data.name,
        description=item_data.description,
        category=item_data.category,
        location=item_data.location,
        report_type=report_type,
        status=report_type,  # Starts as "lost" or "found" matching how it was reported
        reported_by_id=item_data.reported_by_id,
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return new_item


def get_all_items(
    db: Session,
    report_type: str | None = None,
    status_filter: str | None = None,
) -> list[models.Item]:
    """Retrieve all items, optionally filtered by report_type or status."""
    query = db.query(models.Item)
    if report_type:
        query = query.filter(models.Item.report_type == report_type)
    if status_filter:
        query = query.filter(models.Item.status == status_filter)
    return query.order_by(models.Item.id).all()


def search_items(
    db: Session,
    category: str | None = None,
    name: str | None = None,
    location: str | None = None,
) -> list[models.Item]:
    """Search items using case-insensitive partial matching on category, name, and location."""
    has_category = bool(category and category.strip())
    has_name = bool(name and name.strip())
    has_location = bool(location and location.strip())
    if not (has_category or has_name or has_location):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one non-empty search filter: category, name, or location.",
        )

    query = db.query(models.Item)
    if has_category:
        query = query.filter(models.Item.category.ilike(f"%{category.strip()}%"))
    if has_name:
        query = query.filter(models.Item.name.ilike(f"%{name.strip()}%"))
    if has_location:
        query = query.filter(models.Item.location.ilike(f"%{location.strip()}%"))
    return query.order_by(models.Item.id).all()


def get_item_by_id(db: Session, item_id: int) -> models.Item:
    """Retrieve one item by ID or raise 404 if it does not exist."""
    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {item_id} was not found.",
        )
    return item


def update_item(db: Session, item_id: int, item_data: schemas.ItemUpdate) -> models.Item:
    """Update fields on an existing item."""
    item = get_item_by_id(db, item_id)
    update_fields = item_data.model_dump(exclude_unset=True)
    if not update_fields:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Provide at least one field to update (name, description, category, location, or status).",
        )

    for field_name, value in update_fields.items():
        setattr(item, field_name, value)

    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, item_id: int) -> dict[str, str]:
    """Delete an item by ID unless it has active (pending) or approved claims."""
    item = get_item_by_id(db, item_id)
    blocking_claim = (
        db.query(models.Claim)
        .filter(
            models.Claim.item_id == item_id,
            models.Claim.status.in_(["pending", "approved"]),
        )
        .first()
    )
    if blocking_claim:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete item {item_id} because it has a '{blocking_claim.status}' claim (ID {blocking_claim.id}).",
        )

    item_name = item.name
    db.delete(item)
    db.commit()
    return {"message": f"Item with ID {item_id} ('{item_name}') has been deleted."}
