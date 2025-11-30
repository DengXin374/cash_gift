"""Admin API routes for platform user management.

Implements Requirements 10.1 and 10.2:
- View user list with registration info and activity status
- Search users by nickname, openid, or registration date
"""
from datetime import datetime
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_permissions, CurrentAdmin
from app.models.admin import AdminUser
from app.schemas.admin import (
    Permission,
    PlatformUserInfo,
    PlatformUserListRequest,
    PlatformUserListResponse,
    PlatformUserStatusUpdate,
)
from app.services.admin_user_service import AdminUserService


router = APIRouter(prefix="/users", tags=["Admin - User Management"])


@router.get(
    "",
    response_model=PlatformUserListResponse,
    summary="List platform users",
    description="Get a paginated list of platform users with optional search filters. "
                "Supports filtering by nickname, openid, registration date, and status.",
)
async def list_users(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    nickname: Optional[str] = Query(default=None, max_length=64, description="Search by nickname (partial match)"),
    openid: Optional[str] = Query(default=None, max_length=64, description="Search by openid (exact match)"),
    start_date: Optional[datetime] = Query(default=None, description="Filter by registration date (start)"),
    end_date: Optional[datetime] = Query(default=None, description="Filter by registration date (end)"),
    status: Optional[int] = Query(default=None, ge=0, le=1, description="Filter by status: 1=active, 0=disabled"),
) -> PlatformUserListResponse:
    """List platform users with pagination and search filters.
    
    Requires USER_VIEW permission.
    
    Args:
        admin: Current authenticated admin (with USER_VIEW permission)
        db: Database session
        page: Page number (1-indexed)
        page_size: Items per page
        nickname: Search by nickname (partial match, case-insensitive)
        openid: Search by openid (exact match)
        start_date: Filter by registration date (start)
        end_date: Filter by registration date (end)
        status: Filter by status (1=active, 0=disabled)
        
    Returns:
        PlatformUserListResponse with paginated users
    """
    service = AdminUserService(db)
    
    request = PlatformUserListRequest(
        page=page,
        page_size=page_size,
        nickname=nickname,
        openid=openid,
        start_date=start_date,
        end_date=end_date,
        status=status,
    )
    
    return await service.list_users(request)


@router.get(
    "/search",
    response_model=PlatformUserListResponse,
    summary="Search platform users",
    description="Search platform users by nickname or openid. "
                "This is a convenience endpoint that searches across multiple fields.",
)
async def search_users(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str = Query(..., min_length=1, max_length=64, description="Search query (matches nickname or openid)"),
    page: int = Query(default=1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
) -> PlatformUserListResponse:
    """Search platform users by nickname or openid.
    
    Requires USER_VIEW permission.
    
    Args:
        admin: Current authenticated admin (with USER_VIEW permission)
        db: Database session
        q: Search query text
        page: Page number (1-indexed)
        page_size: Items per page
        
    Returns:
        PlatformUserListResponse with matching users
    """
    service = AdminUserService(db)
    return await service.search_users(q, page, page_size)


@router.get(
    "/{user_id}",
    response_model=PlatformUserInfo,
    summary="Get platform user details",
    description="Get detailed information about a specific platform user.",
)
async def get_user(
    user_id: int,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformUserInfo:
    """Get platform user details by ID.
    
    Requires USER_VIEW permission.
    
    Args:
        user_id: User ID
        admin: Current authenticated admin (with USER_VIEW permission)
        db: Database session
        
    Returns:
        PlatformUserInfo with user details
        
    Raises:
        HTTPException: 404 if user not found
    """
    service = AdminUserService(db)
    user = await service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    return PlatformUserInfo(
        id=user.id,
        openid=user.openid,
        unionid=user.unionid,
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        mobile=user.mobile,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.put(
    "/{user_id}/status",
    response_model=PlatformUserInfo,
    summary="Update platform user status",
    description="Enable or disable a platform user account. "
                "Disabled users cannot log in or access their data.",
)
async def update_user_status(
    user_id: int,
    status_update: PlatformUserStatusUpdate,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_MANAGE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformUserInfo:
    """Update platform user status (enable/disable).
    
    Implements Requirements 10.3 and 10.4:
    - Disable a user to prevent login and data access
    - Enable a disabled user to restore full access
    
    Requires USER_MANAGE permission.
    
    Args:
        user_id: User ID
        status_update: New status (1=active, 0=disabled)
        admin: Current authenticated admin (with USER_MANAGE permission)
        db: Database session
        
    Returns:
        PlatformUserInfo with updated user details
        
    Raises:
        HTTPException: 404 if user not found
    """
    service = AdminUserService(db)
    user = await service.update_user_status(user_id, status_update.status)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    await db.commit()
    
    return PlatformUserInfo(
        id=user.id,
        openid=user.openid,
        unionid=user.unionid,
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        mobile=user.mobile,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post(
    "/{user_id}/disable",
    response_model=PlatformUserInfo,
    summary="Disable platform user",
    description="Disable a platform user account. "
                "The user will not be able to log in or access their data.",
)
async def disable_user(
    user_id: int,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_MANAGE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformUserInfo:
    """Disable a platform user account.
    
    Implements Requirement 10.3:
    - Disable a user to prevent login and data access
    
    Requires USER_MANAGE permission.
    
    Args:
        user_id: User ID
        admin: Current authenticated admin (with USER_MANAGE permission)
        db: Database session
        
    Returns:
        PlatformUserInfo with updated user details
        
    Raises:
        HTTPException: 404 if user not found
    """
    service = AdminUserService(db)
    user = await service.update_user_status(user_id, 0)  # 0 = disabled
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    await db.commit()
    
    return PlatformUserInfo(
        id=user.id,
        openid=user.openid,
        unionid=user.unionid,
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        mobile=user.mobile,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )


@router.post(
    "/{user_id}/enable",
    response_model=PlatformUserInfo,
    summary="Enable platform user",
    description="Enable a disabled platform user account. "
                "The user will be able to log in and access their data again.",
)
async def enable_user(
    user_id: int,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.USER_MANAGE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> PlatformUserInfo:
    """Enable a disabled platform user account.
    
    Implements Requirement 10.4:
    - Enable a disabled user to restore full access
    
    Requires USER_MANAGE permission.
    
    Args:
        user_id: User ID
        admin: Current authenticated admin (with USER_MANAGE permission)
        db: Database session
        
    Returns:
        PlatformUserInfo with updated user details
        
    Raises:
        HTTPException: 404 if user not found
    """
    service = AdminUserService(db)
    user = await service.update_user_status(user_id, 1)  # 1 = active
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    
    await db.commit()
    
    return PlatformUserInfo(
        id=user.id,
        openid=user.openid,
        unionid=user.unionid,
        nickname=user.nickname,
        avatar_url=user.avatar_url,
        mobile=user.mobile,
        status=user.status,
        created_at=user.created_at,
        updated_at=user.updated_at,
    )
