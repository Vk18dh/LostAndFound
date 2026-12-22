from datetime import datetime, timezone

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas


def utc_now() -> datetime:
    """Return the current UTC date and time."""
    return datetime.now(timezone.utc)


def create_claim(db: Session, claim_data: schemas.ClaimCreate) -> models.Claim:
    """
    Submit a new ownership claim with 'pending' status.
    Submitting a claim does NOT grant ownership until an admin approves it.
    """
    item = db.query(models.Item).filter(models.Item.id == claim_data.item_id).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Item with ID {claim_data.item_id} was not found.",
        )

    claimant = db.query(models.User).filter(models.User.id == claim_data.claimant_id).first()
    if not claimant:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claimant user with ID {claim_data.claimant_id} was not found.",
        )

    if item.report_type != "found":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claims can only be submitted for 'found' items. Item {item.id} was reported as '{item.report_type}'.",
        )

    if item.status == "returned":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Item {item.id} has already been returned and cannot be claimed.",
        )

    if item.status == "claimed":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Item {item.id} already has an approved claim.",
        )

    duplicate_pending = (
        db.query(models.Claim)
        .filter(
            models.Claim.item_id == claim_data.item_id,
            models.Claim.claimant_id == claim_data.claimant_id,
            models.Claim.status == "pending",
        )
        .first()
    )
    if duplicate_pending:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"User {claim_data.claimant_id} already has a pending claim (ID {duplicate_pending.id}) for item {claim_data.item_id}.",
        )

    new_claim = models.Claim(
        item_id=claim_data.item_id,
        claimant_id=claim_data.claimant_id,
        proof_description=claim_data.proof_description,
        status="pending",
    )
    db.add(new_claim)
    db.commit()
    db.refresh(new_claim)
    return new_claim


def get_claims(
    db: Session,
    status_filter: str | None = None,
    item_id: int | None = None,
    claimant_id: int | None = None,
) -> list[models.Claim]:
    """Retrieve claims, optionally filtered by status, item_id, or claimant_id."""
    query = db.query(models.Claim)
    if status_filter:
        query = query.filter(models.Claim.status == status_filter)
    if item_id is not None:
        query = query.filter(models.Claim.item_id == item_id)
    if claimant_id is not None:
        query = query.filter(models.Claim.claimant_id == claimant_id)
    return query.order_by(models.Claim.id).all()


def review_claim(db: Session, claim_id: int, review_data: schemas.ClaimReview) -> models.Claim:
    """
    Allow an administrator to approve or reject a pending claim.
    Approving updates the item's status ('returned' or 'claimed') and rejects
    any other pending claims on the same item.
    """
    claim = db.query(models.Claim).filter(models.Claim.id == claim_id).first()
    if not claim:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Claim with ID {claim_id} was not found.",
        )

    admin_user = db.query(models.User).filter(models.User.id == review_data.admin_id).first()
    if not admin_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Admin user with ID {review_data.admin_id} was not found.",
        )

    if admin_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"User {admin_user.id} ('{admin_user.name}') has role '{admin_user.role}'. Only an admin can review claims.",
        )

    if claim.status != "pending":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Claim {claim_id} has already been '{claim.status}' and cannot be reviewed again.",
        )

    if review_data.status == "rejected" and review_data.mark_returned:
        # Note: if the caller explicitly passed status='rejected', ignore default True unless we check cleanly.
        # Wait: let's check! If mark_returned defaults to True in schema, a caller sending ONLY
        # {"admin_id": 2, "status": "rejected"} would trigger mark_returned=True by default!
        # Let's check model_fields_set so we only error if the caller EXPLICITLY sent mark_returned=True!
        if "mark_returned" in review_data.model_fields_set:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot set mark_returned=true when rejecting a claim.",
            )

    now = utc_now()
    claim.status = review_data.status
    claim.admin_notes = review_data.admin_notes
    claim.reviewed_at = now

    if review_data.status == "approved":
        item = db.query(models.Item).filter(models.Item.id == claim.item_id).first()
        if item.status in ("claimed", "returned"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Item {item.id} is already '{item.status}'.",
            )
        item.status = "returned" if review_data.mark_returned else "claimed"

        # Automatically reject any other pending claims for the same item.
        other_pending = (
            db.query(models.Claim)
            .filter(
                models.Claim.item_id == claim.item_id,
                models.Claim.id != claim.id,
                models.Claim.status == "pending",
            )
            .all()
        )
        for other in other_pending:
            other.status = "rejected"
            other.admin_notes = f"Rejected automatically because claim {claim.id} was approved."
            other.reviewed_at = now

    db.commit()
    db.refresh(claim)
    return claim
