from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class UserCreate(BaseModel):
    """
    Request schema for creating (registering) a new user.
    Pydantic validates incoming JSON against these rules before the endpoint runs.
    """

    name: str = Field(..., min_length=2, max_length=100, examples=["Aarav Sharma"])
    email: str = Field(..., min_length=5, max_length=150, examples=["aarav@campus.edu"])
    phone: str | None = Field(default=None, max_length=30, examples=["9876543210"])
    role: Literal["student", "admin"] = Field(default="student", examples=["student"])

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Name must contain at least 2 non-space characters.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_and_normalize_email(cls, value: str) -> str:
        cleaned = value.strip().lower()
        if "@" not in cleaned or cleaned.startswith("@") or cleaned.endswith("@"):
            raise ValueError("Please provide a valid email address.")
        local_part, domain_part = cleaned.split("@", 1)
        if not local_part or "." not in domain_part or domain_part.startswith(".") or domain_part.endswith("."):
            raise ValueError("Please provide a valid email domain (e.g., user@campus.edu).")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        if not cleaned:
            return None
        if len(cleaned) < 7:
            raise ValueError("Phone number must be at least 7 characters long.")
        return cleaned


class UserResponse(BaseModel):
    """
    Response schema returned by the API when sending user data back to the client.
    `from_attributes=True` lets Pydantic read values directly from SQLAlchemy User objects.
    """

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    phone: str | None
    role: str
    created_at: datetime


# -------------------- Item Schemas (Phase 4) --------------------


def _clean_required_text(value: str, field_name: str) -> str:
    """Trim surrounding spaces and reject blank or 1-character values."""
    cleaned = value.strip()
    if len(cleaned) < 2:
        raise ValueError(f"{field_name} must contain at least 2 non-space characters.")
    return cleaned


class ItemCreate(BaseModel):
    """
    Request schema for reporting a lost or found item.
    `report_type` and initial `status` are set automatically by the endpoint (`/lost` or `/found`).
    """

    name: str = Field(..., min_length=2, max_length=120, examples=["Black Leather Wallet"])
    description: str | None = Field(
        default=None,
        max_length=500,
        examples=["Contains student ID and metro card inside"],
    )
    category: str = Field(..., min_length=2, max_length=60, examples=["Wallet"])
    location: str = Field(..., min_length=2, max_length=150, examples=["Main Library 2nd Floor"])
    reported_by_id: int = Field(..., gt=0, examples=[1])

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        return _clean_required_text(value, "Item name")

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str) -> str:
        return _clean_required_text(value, "Category")

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str) -> str:
        return _clean_required_text(value, "Location")

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None


class ItemUpdate(BaseModel):
    """
    Request schema for updating an existing item via PUT /items/{item_id}.
    Any provided field is validated and updated.
    """

    name: str | None = Field(default=None, min_length=2, max_length=120)
    description: str | None = Field(default=None, max_length=500)
    category: str | None = Field(default=None, min_length=2, max_length=60)
    location: str | None = Field(default=None, min_length=2, max_length=150)
    status: Literal["lost", "found", "claimed", "returned"] | None = Field(default=None)

    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str | None) -> str | None:
        return _clean_required_text(value, "Item name") if value is not None else None

    @field_validator("category")
    @classmethod
    def validate_category(cls, value: str | None) -> str | None:
        return _clean_required_text(value, "Category") if value is not None else None

    @field_validator("location")
    @classmethod
    def validate_location(cls, value: str | None) -> str | None:
        return _clean_required_text(value, "Location") if value is not None else None

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None

    @model_validator(mode="after")
    def reject_explicit_nulls_for_required_fields(self):
        for field_name in ("name", "category", "location", "status"):
            if field_name in self.model_fields_set and getattr(self, field_name) is None:
                raise ValueError(f"'{field_name}' cannot be null.")
        return self


class ItemResponse(BaseModel):
    """Response schema returned when sending item details back to the client."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None
    category: str
    location: str
    report_type: str
    status: str
    date_reported: datetime
    reported_by_id: int


# -------------------- Claim Schemas (Phase 5) --------------------


class ClaimCreate(BaseModel):
    """Request schema for submitting an ownership claim on a found item."""

    item_id: int = Field(..., gt=0, examples=[2])
    claimant_id: int = Field(..., gt=0, examples=[1])
    proof_description: str = Field(
        ...,
        min_length=5,
        max_length=500,
        examples=["Silver steel bottle with a small dent near the cap"],
    )

    @field_validator("proof_description")
    @classmethod
    def validate_proof(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 5:
            raise ValueError("Proof description must contain at least 5 non-space characters.")
        return cleaned


class ClaimReview(BaseModel):
    """
    Request schema for an administrator to approve or reject a claim via PATCH /claims/{claim_id}.
    """

    admin_id: int = Field(..., gt=0, examples=[2])
    status: Literal["approved", "rejected"]
    admin_notes: str | None = Field(
        default=None,
        max_length=300,
        examples=["Verified student details and bottle dent in person."],
    )
    mark_returned: bool = Field(
        default=True,
        description="When approving, marks the item status as 'returned' (true) or 'claimed' (false).",
    )

    @field_validator("admin_notes")
    @classmethod
    def clean_notes(cls, value: str | None) -> str | None:
        if value is None:
            return None
        cleaned = value.strip()
        return cleaned if cleaned else None


class ClaimResponse(BaseModel):
    """Response schema returned when sending claim details back to the client."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    item_id: int
    claimant_id: int
    proof_description: str
    status: str
    admin_notes: str | None
    created_at: datetime
    reviewed_at: datetime | None
