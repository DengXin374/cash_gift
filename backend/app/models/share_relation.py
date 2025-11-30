"""Share relation models for family data sharing."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, String, DateTime, ForeignKey, UniqueConstraint, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class ShareRelation(Base):
    """Share relation model for family data sharing.
    
    Attributes:
        id: Primary key
        sharer_id: User who shares their data
        viewer_id: User who can view the shared data
        created_at: Creation timestamp
    """
    
    __tablename__ = "share_relations"
    __table_args__ = (
        UniqueConstraint("sharer_id", "viewer_id", name="uq_share_relations"),
        Index("idx_share_relations_sharer", "sharer_id"),
        Index("idx_share_relations_viewer", "viewer_id"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sharer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    viewer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    sharer: Mapped["User"] = relationship(
        "User", foreign_keys=[sharer_id], back_populates="shared_to_others"
    )
    viewer: Mapped["User"] = relationship(
        "User", foreign_keys=[viewer_id], back_populates="shared_from_others"
    )
    
    def __repr__(self) -> str:
        return f"<ShareRelation(sharer_id={self.sharer_id}, viewer_id={self.viewer_id})>"


class ShareInvite(Base):
    """Share invitation model for generating invite codes.
    
    Attributes:
        id: Primary key
        sharer_id: User who creates the invitation
        invite_code: Unique invitation code
        expires_at: Expiration timestamp
        used_at: Timestamp when the invite was used
        used_by: User who used the invite
        created_at: Creation timestamp
    """
    
    __tablename__ = "share_invites"
    __table_args__ = (
        Index("idx_share_invites_code", "invite_code"),
        Index("idx_share_invites_sharer", "sharer_id"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    sharer_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    invite_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    used_by: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    sharer: Mapped["User"] = relationship(
        "User", foreign_keys=[sharer_id], back_populates="share_invites"
    )
    
    def __repr__(self) -> str:
        return f"<ShareInvite(code={self.invite_code}, expires_at={self.expires_at})>"
    
    @property
    def is_expired(self) -> bool:
        """Check if the invitation has expired."""
        return datetime.utcnow() > self.expires_at
    
    @property
    def is_used(self) -> bool:
        """Check if the invitation has been used."""
        return self.used_at is not None
