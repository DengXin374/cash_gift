"""Admin models for backend management system."""
from datetime import datetime
from typing import TYPE_CHECKING, Any

from sqlalchemy import BigInteger, String, SmallInteger, DateTime, ForeignKey, Text, Index
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Role(Base):
    """Role model for admin permission management.
    
    Attributes:
        id: Primary key
        name: Role name (unique)
        description: Role description
        permissions: JSON array of permission strings
        created_at: Creation timestamp
    """
    
    __tablename__ = "roles"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    permissions: Mapped[dict | None] = mapped_column(JSONB, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    # Relationships
    admin_users: Mapped[list["AdminUser"]] = relationship(
        "AdminUser", back_populates="role"
    )
    
    def __repr__(self) -> str:
        return f"<Role(id={self.id}, name={self.name})>"


class AdminUser(Base):
    """Admin user model for backend management.
    
    Attributes:
        id: Primary key
        username: Login username (unique)
        password_hash: Hashed password
        nickname: Display name
        role_id: Foreign key to roles table
        status: Account status (1=active, 0=disabled)
        last_login_at: Last login timestamp
        created_at: Creation timestamp
        updated_at: Last update timestamp
    """
    
    __tablename__ = "admin_users"
    __table_args__ = (
        Index("idx_admin_users_username", "username"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(128), nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(64), nullable=True)
    role_id: Mapped[int | None] = mapped_column(
        BigInteger, ForeignKey("roles.id", ondelete="SET NULL"), nullable=True
    )
    status: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    last_login_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    # Relationships
    role: Mapped["Role | None"] = relationship("Role", back_populates="admin_users")
    
    def __repr__(self) -> str:
        return f"<AdminUser(id={self.id}, username={self.username})>"
    
    @property
    def is_active(self) -> bool:
        """Check if admin account is active."""
        return self.status == 1


class SystemConfig(Base):
    """System configuration model.
    
    Attributes:
        id: Primary key
        config_key: Configuration key (unique)
        config_value: Configuration value
        description: Configuration description
        updated_by: Admin user who last updated
        updated_at: Last update timestamp
    """
    
    __tablename__ = "system_configs"
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    config_key: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    config_value: Mapped[str | None] = mapped_column(Text, nullable=True)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
    updated_by: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    
    def __repr__(self) -> str:
        return f"<SystemConfig(key={self.config_key})>"


class AIRequestLog(Base):
    """AI request log model for tracking AI service usage.
    
    Attributes:
        id: Primary key
        user_id: User who made the request
        request_type: Type of AI request (parse_text/query/ocr)
        input_summary: Summary of input data
        output_summary: Summary of output data
        latency_ms: Request latency in milliseconds
        success: Whether the request was successful
        error_message: Error message if failed
        created_at: Creation timestamp
    """
    
    __tablename__ = "ai_request_logs"
    __table_args__ = (
        Index("idx_ai_logs_user", "user_id"),
        Index("idx_ai_logs_type", "request_type"),
        Index("idx_ai_logs_created", "created_at"),
    )
    
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    user_id: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    request_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    input_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    output_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    latency_ms: Mapped[int | None] = mapped_column(BigInteger, nullable=True)
    success: Mapped[bool | None] = mapped_column(nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    
    def __repr__(self) -> str:
        return f"<AIRequestLog(id={self.id}, type={self.request_type})>"
