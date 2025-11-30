"""Ledger record model for gift money transactions."""
from datetime import datetime, date
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    BigInteger, String, SmallInteger, DateTime, Date,
    ForeignKey, Index, Numeric
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.contact import Contact


class LedgerRecord(Base):
    """Ledger record model for gift money transactions.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        contact_id: Foreign key to contacts table (optional)
        direction: Transaction direction (1=income/收入, -1=expense/支出)
        amount: Transaction amount
        event_type: Event type (e.g., 结婚, 满月, 生日, 乔迁, 丧事)
        event_date: Date of the event
        channel: Record creation channel (manual/ai_text/ocr/excel)
        remark: Additional notes
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """
    
    __tablename__ = "ledger_records"
    __table_args__ = (
        Index("idx_ledger_user_date", "user_id", "event_date"),
        Index("idx_ledger_user_contact", "user_id", "contact_id"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    contact_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("contacts.id", ondelete="SET NULL"), nullable=True
    )
    direction: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="ledger_records")
    contact: Mapped["Contact | None"] = relationship(
        "Contact", back_populates="ledger_records"
    )
    
    def __repr__(self) -> str:
        return f"<LedgerRecord(id={self.id}, amount={self.amount}, direction={self.direction})>"
    
    @property
    def is_income(self) -> bool:
        """Check if this is an income record."""
        return self.direction == 1
    
    @property
    def is_expense(self) -> bool:
        """Check if this is an expense record."""
        return self.direction == -1
