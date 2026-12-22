from typing import Literal

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.services import claim_service

router = APIRouter(prefix="/claims", tags=["Claims"])


@router.post("", response_model=schemas.ClaimResponse, status_code=status.HTTP_201_CREATED)
def submit_claim(claim_data: schemas.ClaimCreate, db: Session = Depends(get_db)):
    """Submit a new ownership claim for a found item (starts as 'pending')."""
    return claim_service.create_claim(db, claim_data)


@router.get("", response_model=list[schemas.ClaimResponse])
def list_claims(
    status_filter: Literal["pending", "approved", "rejected"] | None = Query(
        default=None, alias="status"
    ),
    item_id: int | None = Query(default=None, gt=0),
    claimant_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
):
    """Retrieve all claims, optionally filtered by status, item_id, or claimant_id."""
    return claim_service.get_claims(
        db,
        status_filter=status_filter,
        item_id=item_id,
        claimant_id=claimant_id,
    )


@router.patch("/{claim_id}", response_model=schemas.ClaimResponse)
def review_claim(
    review_data: schemas.ClaimReview,
    claim_id: int = Path(..., gt=0, description="Positive integer ID of the claim"),
    db: Session = Depends(get_db),
):
    """
    Administrator action: approve or reject a pending ownership claim.
    Approving updates the item's status to 'returned' (or 'claimed').
    """
    return claim_service.review_claim(db, claim_id, review_data)
