"""Import batch model for tracking bulk imports."""
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import BigInteger, String, Integer, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    from app.models.user import User


class ImportBatch(Base):
    """Import batch model for tracking Excel imports.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        type: Import type (ocr/excel)
        status: Import status (pending/processing/success/failed)
        file_url: URL to the uploaded file
        total_count: Total number of records to import
        success_count: Number of successfully imported records
        failed_count: Number of failed records
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """
    
    __tablename__ = "import_batches"
    __table_args__ = (
        Index("idx_import_batches_user", "user_id"),
        Index("idx_import_batches_status", "status"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    file_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    total_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User")
    
    def __repr__(self) -> str:
        return f"<ImportBatch(id={self.id}, type={self.type}, status={self.status})>"
