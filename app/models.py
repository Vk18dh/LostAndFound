from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


def utc_now():
    """Return the current UTC date and time (timezone-aware)."""
    return datetime.now(timezone.utc)


class User(Base):
    """Represents a campus user (student or staff/admin) in the `users` table."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    phone = Column(String(30), nullable=True)
    role = Column(String(20), nullable=False, default="student")
    created_at = Column(DateTime, nullable=False, default=utc_now)

    # Relationships: lets us access `user.items` and `user.claims` in Python.
    items = relationship("Item", back_populates="reporter", cascade="all, delete-orphan")
    claims = relationship("Claim", back_populates="claimant", cascade="all, delete-orphan")


class Item(Base):
    """Represents a lost or found item in the `items` table."""

    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False, index=True)
    description = Column(Text, nullable=True)
    category = Column(String(60), nullable=False, index=True)
    location = Column(String(150), nullable=False, index=True)
    report_type = Column(String(20), nullable=False)  # "lost" or "found"
    status = Column(String(20), nullable=False, default="lost")  # "lost", "found", "claimed", "returned"
    date_reported = Column(DateTime, nullable=False, default=utc_now)

    # Foreign Key: links every item to the `id` column in the `users` table.
    reported_by_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Relationships: lets us access `item.reporter` and `item.claims` in Python.
    reporter = relationship("User", back_populates="items")
    claims = relationship("Claim", back_populates="item", cascade="all, delete-orphan")


class Claim(Base):
    """Represents an ownership claim submitted by a user for an item."""

    __tablename__ = "claims"

    id = Column(Integer, primary_key=True, index=True)

    # Foreign Keys: links each claim to one item and one claimant user.
    item_id = Column(Integer, ForeignKey("items.id"), nullable=False)
    claimant_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    proof_description = Column(Text, nullable=False)
    status = Column(String(20), nullable=False, default="pending")  # "pending", "approved", "rejected"
    admin_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, nullable=False, default=utc_now)
    reviewed_at = Column(DateTime, nullable=True)

    # Relationships: lets us access `claim.item` and `claim.claimant` in Python.
    item = relationship("Item", back_populates="claims")
    claimant = relationship("User", back_populates="claims")
