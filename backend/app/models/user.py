"""User model for authentication and user management."""
from datetime import datetime
from typing import TYPE_CHECKING, List

from sqlalchemy import BigInteger, String, SmallInteger, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.contact import Contact
    from app.models.ledger_record import LedgerRecord
    from app.models.share_relation import ShareRelation, ShareInvite


class User(Base):
    """User model for WeChat mini-program users.
    
    Attributes:
        id: Primary key
        openid: WeChat OpenID (unique identifier)
        unionid: WeChat UnionID (cross-platform identifier)
        nickname: User display name
        avatar_url: User avatar URL
        mobile: User mobile phone number
        status: Account status (1=active, 0=disabled)
        created_at: Account creation timestamp
        updated_at: Last update timestamp
    """
    
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    unionid: Mapped[str | None] = mapped_column(String(64), nullable=True)
    nickname: Mapped[str | None] = mapped_column(String(64), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(20), nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    contacts: Mapped[List["Contact"]] = relationship(
        "Contact", back_populates="user", cascade="all, delete-orphan"
    )
    ledger_records: Mapped[List["LedgerRecord"]] = relationship(
        "LedgerRecord", back_populates="user", cascade="all, delete-orphan"
    )
    shared_to_others: Mapped[List["ShareRelation"]] = relationship(
        "ShareRelation",
        foreign_keys="ShareRelation.sharer_id",
        back_populates="sharer",
        cascade="all, delete-orphan"
    )
    shared_from_others: Mapped[List["ShareRelation"]] = relationship(
        "ShareRelation",
        foreign_keys="ShareRelation.viewer_id",
        back_populates="viewer",
        cascade="all, delete-orphan"
    )
    share_invites: Mapped[List["ShareInvite"]] = relationship(
        "ShareInvite",
        foreign_keys="ShareInvite.sharer_id",
        back_populates="sharer",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<User(id={self.id}, nickname={self.nickname})>"
    
    @property
    def is_active(self) -> bool:
        """Check if user account is active."""
        return self.status == 1
