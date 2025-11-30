"""Admin user service for managing platform users.

This service provides functionality for administrators to view, search,
and manage platform users (WeChat mini-program users).
"""
from datetime import datetime
from typing import Optional, List, Tuple

from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.admin import (
    PlatformUserInfo,
    PlatformUserListRequest,
    PlatformUserListResponse,
)


class AdminUserService:
    """Service for admin management of platform users.
    
    Implements Requirements 10.1 and 10.2:
    - View user list with registration info and activity status
    - Search users by nickname, openid, or registration date
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize admin user service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get a platform user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def list_users(
        self,
        request: PlatformUserListRequest,
    ) -> PlatformUserListResponse:
        """List platform users with pagination and search filters.
        
        Implements Requirements 10.1 and 10.2:
        - Display all users with registration info and activity status
        - Support search by nickname, openid, or registration date
        
        Args:
            request: List request with pagination and search parameters
            
        Returns:
            PlatformUserListResponse with paginated users
        """
        # Build base query
        query = select(User)
        conditions = []
        
        # Apply search filters
        if request.nickname:
            # Partial match for nickname (case-insensitive)
            conditions.append(User.nickname.ilike(f"%{request.nickname}%"))
        
        if request.openid:
            # Exact match for openid
            conditions.append(User.openid == request.openid)
        
        if request.start_date:
            # Filter by registration date (start)
            conditions.append(User.created_at >= request.start_date)
        
        if request.end_date:
            # Filter by registration date (end)
            conditions.append(User.created_at <= request.end_date)
        
        if request.status is not None:
            # Filter by status
            conditions.append(User.status == request.status)
        
        # Apply conditions to query
        if conditions:
            query = query.where(and_(*conditions))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply ordering (newest first by registration date)
        query = query.order_by(User.created_at.desc(), User.id.desc())
        
        # Apply pagination
        offset = (request.page - 1) * request.page_size
        query = query.offset(offset).limit(request.page_size)
        
        # Execute query
        result = await self.db.execute(query)
        users = result.scalars().all()
        
        # Build response items
        items = [
            PlatformUserInfo(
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
            for user in users
        ]
        
        # Calculate total pages
        pages = (total + request.page_size - 1) // request.page_size if total > 0 else 1
        
        return PlatformUserListResponse(
            items=items,
            total=total,
            page=request.page,
            page_size=request.page_size,
            pages=pages,
        )
    
    async def search_users(
        self,
        query_text: str,
        page: int = 1,
        page_size: int = 20,
    ) -> PlatformUserListResponse:
        """Search platform users by nickname or openid.
        
        This is a convenience method that searches across multiple fields.
        
        Args:
            query_text: Search text to match against nickname or openid
            page: Page number (1-indexed)
            page_size: Items per page
            
        Returns:
            PlatformUserListResponse with matching users
        """
        # Build query with OR conditions for search
        query = select(User).where(
            or_(
                User.nickname.ilike(f"%{query_text}%"),
                User.openid.ilike(f"%{query_text}%"),
            )
        )
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply ordering and pagination
        query = query.order_by(User.created_at.desc(), User.id.desc())
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # Execute query
        result = await self.db.execute(query)
        users = result.scalars().all()
        
        # Build response items
        items = [
            PlatformUserInfo(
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
            for user in users
        ]
        
        # Calculate total pages
        pages = (total + page_size - 1) // page_size if total > 0 else 1
        
        return PlatformUserListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    
    async def update_user_status(
        self,
        user_id: int,
        status: int,
    ) -> Optional[User]:
        """Update a platform user's status.
        
        This method is used to enable/disable user accounts.
        Note: This is part of task 17.2, but included here for completeness.
        
        Args:
            user_id: User ID
            status: New status (1=active, 0=disabled)
            
        Returns:
            Updated User if found, None otherwise
        """
        user = await self.get_user_by_id(user_id)
        if not user:
            return None
        
        user.status = status
        user.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(user)
        return user
