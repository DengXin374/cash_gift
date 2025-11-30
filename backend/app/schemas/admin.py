"""Pydantic schemas for admin authentication and management."""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field


# ============ Authentication Schemas ============

class AdminLoginRequest(BaseModel):
    """Request schema for admin login."""
    username: str = Field(..., min_length=1, max_length=64, description="Admin username")
    password: str = Field(..., min_length=1, description="Admin password")


class AdminTokenResponse(BaseModel):
    """Response schema for admin JWT tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class AdminRefreshTokenRequest(BaseModel):
    """Request schema for admin token refresh."""
    refresh_token: str = Field(..., min_length=1)


class AdminInfo(BaseModel):
    """Admin user information response schema."""
    id: int
    username: str
    nickname: Optional[str] = None
    role_id: Optional[int] = None
    role_name: Optional[str] = None
    permissions: List[str] = []
    status: int
    last_login_at: Optional[datetime] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class AdminLoginResponse(BaseModel):
    """Response schema for admin login."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    admin: AdminInfo


# ============ Role Management Schemas ============

class RoleBase(BaseModel):
    """Base schema for role data."""
    name: str = Field(..., min_length=1, max_length=64, description="Role name")
    description: Optional[str] = Field(None, max_length=255, description="Role description")
    permissions: List[str] = Field(default_factory=list, description="List of permission strings")


class RoleCreate(RoleBase):
    """Schema for creating a new role."""
    pass


class RoleUpdate(BaseModel):
    """Schema for updating a role."""
    name: Optional[str] = Field(None, min_length=1, max_length=64)
    description: Optional[str] = Field(None, max_length=255)
    permissions: Optional[List[str]] = None


class RoleInfo(RoleBase):
    """Role information response schema."""
    id: int
    created_at: datetime
    
    model_config = {"from_attributes": True}


class RoleListResponse(BaseModel):
    """Response schema for role list."""
    items: List[RoleInfo]
    total: int


# ============ Admin User Management Schemas ============

class AdminUserCreate(BaseModel):
    """Schema for creating a new admin user."""
    username: str = Field(..., min_length=1, max_length=64, description="Admin username")
    password: str = Field(..., min_length=6, description="Admin password (min 6 chars)")
    nickname: Optional[str] = Field(None, max_length=64, description="Display name")
    role_id: Optional[int] = Field(None, description="Role ID to assign")


class AdminUserUpdate(BaseModel):
    """Schema for updating an admin user."""
    nickname: Optional[str] = Field(None, max_length=64)
    role_id: Optional[int] = None
    status: Optional[int] = Field(None, ge=0, le=1, description="Status: 1=active, 0=disabled")


class AdminPasswordChange(BaseModel):
    """Schema for changing admin password."""
    old_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6)


class AdminUserListResponse(BaseModel):
    """Response schema for admin user list."""
    items: List[AdminInfo]
    total: int


# ============ Platform User Management Schemas ============

class PlatformUserInfo(BaseModel):
    """Platform user (WeChat mini-program user) information response schema."""
    id: int
    openid: str
    unionid: Optional[str] = None
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    mobile: Optional[str] = None
    status: int
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class PlatformUserListRequest(BaseModel):
    """Request schema for platform user list with search and pagination."""
    page: int = Field(default=1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    nickname: Optional[str] = Field(None, max_length=64, description="Search by nickname (partial match)")
    openid: Optional[str] = Field(None, max_length=64, description="Search by openid (exact match)")
    start_date: Optional[datetime] = Field(None, description="Filter by registration date (start)")
    end_date: Optional[datetime] = Field(None, description="Filter by registration date (end)")
    status: Optional[int] = Field(None, ge=0, le=1, description="Filter by status: 1=active, 0=disabled")


class PlatformUserListResponse(BaseModel):
    """Response schema for platform user list."""
    items: List[PlatformUserInfo]
    total: int
    page: int
    page_size: int
    pages: int


class PlatformUserStatusUpdate(BaseModel):
    """Schema for updating platform user status."""
    status: int = Field(..., ge=0, le=1, description="Status: 1=active, 0=disabled")


# ============ Permission Constants ============

class Permission:
    """Permission constants for RBAC."""
    # User management
    USER_VIEW = "user:view"
    USER_MANAGE = "user:manage"
    
    # Admin management
    ADMIN_VIEW = "admin:view"
    ADMIN_CREATE = "admin:create"
    ADMIN_UPDATE = "admin:update"
    ADMIN_DELETE = "admin:delete"
    
    # Role management
    ROLE_VIEW = "role:view"
    ROLE_CREATE = "role:create"
    ROLE_UPDATE = "role:update"
    ROLE_DELETE = "role:delete"
    
    # Statistics
    STATS_VIEW = "stats:view"
    STATS_EXPORT = "stats:export"
    
    # System configuration
    CONFIG_VIEW = "config:view"
    CONFIG_UPDATE = "config:update"
    
    # All permissions list
    ALL_PERMISSIONS = [
        USER_VIEW, USER_MANAGE,
        ADMIN_VIEW, ADMIN_CREATE, ADMIN_UPDATE, ADMIN_DELETE,
        ROLE_VIEW, ROLE_CREATE, ROLE_UPDATE, ROLE_DELETE,
        STATS_VIEW, STATS_EXPORT,
        CONFIG_VIEW, CONFIG_UPDATE,
    ]
