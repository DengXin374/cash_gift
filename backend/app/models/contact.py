"""Contact model for managing user contacts."""
from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING, List

from sqlalchemy import BigInteger, String, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.ledger_record import LedgerRecord


class Contact(Base):
    """Contact model for storing user's contacts.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        name: Contact name
        relation_type: Relationship type (e.g., 亲戚, 同事, 同学, 朋友)
        phone: Contact phone number
        note: Additional notes
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """
    
    __tablename__ = "contacts"
    __table_args__ = (
        UniqueConstraint("user_id", "name", name="uq_contacts_user_name"),
        Index("idx_contacts_user_id", "user_id"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    relation_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="contacts")
    ledger_records: Mapped[List["LedgerRecord"]] = relationship(
        "LedgerRecord", back_populates="contact"
    )
    
    def __repr__(self) -> str:
        return f"<Contact(id={self.id}, name={self.name})>"
