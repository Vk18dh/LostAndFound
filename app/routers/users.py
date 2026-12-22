from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

# APIRouter groups related endpoints together cleanly.
# All routes in this file will automatically start with `/users`.
router = APIRouter(prefix="/users", tags=["Users"])


@router.post("", response_model=schemas.UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(user_data: schemas.UserCreate, db: Session = Depends(get_db)):
    """Register a new campus user (student or admin)."""
    existing_user = db.query(models.User).filter(models.User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"A user with email '{user_data.email}' already exists.",
        )

    new_user = models.User(
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        role=user_data.role,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user


@router.get("", response_model=list[schemas.UserResponse])
def get_all_users(db: Session = Depends(get_db)):
    """Retrieve all registered users ordered by ID."""
    return db.query(models.User).order_by(models.User.id).all()


@router.get("/{user_id}", response_model=schemas.UserResponse)
def get_user_by_id(
    user_id: int = Path(..., gt=0, description="Positive integer ID of the user"),
    db: Session = Depends(get_db),
):
    """Retrieve a single user by their unique ID."""
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} was not found.",
        )
    return user
