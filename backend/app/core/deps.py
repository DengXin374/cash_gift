"""Dependency injection utilities for FastAPI."""
from typing import Annotated, Optional, List, Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    verify_access_token,
    verify_admin_access_token,
    TokenExpiredError,
    TokenInvalidError,
)
from app.models.user import User
from app.models.admin import AdminUser
from app.services.auth_service import AuthService
from app.services.admin_auth_service import AdminAuthService


# HTTP Bearer token security scheme
security = HTTPBearer(auto_error=False)


async def get_current_user_id(
    credentials: Annotated[
        Optional[HTTPAuthorizationCredentials], Depends(security)
    ],
) -> int:
    """Extract and verify user_id from JWT token.
    
    Args:
        credentials: HTTP Bearer credentials from request header
        
    Returns:
        User ID from verified token
        
    Raises:
        HTTPException: 401 if token is missing, expired, or invalid
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        user_id = verify_access_token(credentials.credentials)
        return user_id
    except TokenExpiredError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except TokenInvalidError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    user_id: Annotated[int, Depends(get_current_user_id)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Get the current authenticated user.
    
    Args:
        user_id: User ID from verified token
        db: Database session
        
    Returns:
        Current authenticated User
        
    Raises:
        HTTPException: 401 if user not found or disabled
    """
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return user


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Get the current active user.
    
    This is an alias for get_current_user that explicitly checks active status.
    
    Args:
        current_user: Current authenticated user
        
    Returns:
        Current active User
        
    Raises:
        HTTPException: 403 if user is not active
    """
    if not current_user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is disabled",
        )
    return current_user


def require_user_owns_resource(resource_user_id: int, current_user_id: int) -> None:
    """Verify that the current user owns the requested resource.
    
    Args:
        resource_user_id: User ID that owns the resource
        current_user_id: Current authenticated user's ID
        
    Raises:
        HTTPException: 403 if user doesn't own the resource
    """
    if resource_user_id != current_user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied: you don't have permission to access this resource",
        )


# Type aliases for dependency injection
CurrentUser = Annotated[User, Depends(get_current_user)]
CurrentUserId = Annotated[int, Depends(get_current_user_id)]
DbSession = Annotated[AsyncSession, Depends(get_db)]


# ============ Admin Authentication Dependencies ============

async def get_current_admin_payload(
    credentials: Annotated[
        Optional[HTTPAuthorizationCredentials], Depends(security)
    ],
) -> dict:
    """Extract and verify admin payload from JWT token.
    
    Args:
        credentials: HTTP Bearer credentials from request header
        
    Returns:
        Dict containing admin_id, role, and permissions
        
    Raises:
        HTTPException: 401 if token is missing, expired, or invalid
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    try:
        payload = verify_admin_access_token(credentials.credentials)
        return payload
    except TokenExpiredError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except TokenInvalidError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_admin(
    payload: Annotated[dict, Depends(get_current_admin_payload)],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AdminUser:
    """Get the current authenticated admin user.
    
    Args:
        payload: Admin token payload
        db: Database session
        
    Returns:
        Current authenticated AdminUser
        
    Raises:
        HTTPException: 401 if admin not found or disabled
    """
    admin_service = AdminAuthService(db)
    admin = await admin_service.get_admin_by_id(payload["admin_id"])
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin user not found",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin account is disabled",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    return admin


def require_permissions(*required_permissions: str) -> Callable:
    """Create a dependency that requires specific permissions.
    
    Args:
        required_permissions: Permission strings that are required
        
    Returns:
        Dependency function that checks permissions
    """
    async def permission_checker(
        payload: Annotated[dict, Depends(get_current_admin_payload)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> AdminUser:
        """Check if admin has required permissions.
        
        Args:
            payload: Admin token payload
            db: Database session
            
        Returns:
            Current authenticated AdminUser
            
        Raises:
            HTTPException: 403 if admin lacks required permissions
        """
        admin_service = AdminAuthService(db)
        admin = await admin_service.get_admin_by_id(payload["admin_id"])
        
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin user not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not admin.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin account is disabled",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Get admin permissions from token payload
        admin_permissions = payload.get("permissions", [])
        
        # Check if admin has all required permissions
        missing_permissions = [
            p for p in required_permissions if p not in admin_permissions
        ]
        
        if missing_permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Missing required permissions: {', '.join(missing_permissions)}",
            )
        
        return admin
    
    return permission_checker


def require_any_permission(*required_permissions: str) -> Callable:
    """Create a dependency that requires any of the specified permissions.
    
    Args:
        required_permissions: Permission strings (at least one required)
        
    Returns:
        Dependency function that checks permissions
    """
    async def permission_checker(
        payload: Annotated[dict, Depends(get_current_admin_payload)],
        db: Annotated[AsyncSession, Depends(get_db)],
    ) -> AdminUser:
        """Check if admin has any of the required permissions.
        
        Args:
            payload: Admin token payload
            db: Database session
            
        Returns:
            Current authenticated AdminUser
            
        Raises:
            HTTPException: 403 if admin lacks all required permissions
        """
        admin_service = AdminAuthService(db)
        admin = await admin_service.get_admin_by_id(payload["admin_id"])
        
        if not admin:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin user not found",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        if not admin.is_active:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Admin account is disabled",
                headers={"WWW-Authenticate": "Bearer"},
            )
        
        # Get admin permissions from token payload
        admin_permissions = payload.get("permissions", [])
        
        # Check if admin has any of the required permissions
        has_permission = any(p in admin_permissions for p in required_permissions)
        
        if not has_permission:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Requires one of: {', '.join(required_permissions)}",
            )
        
        return admin
    
    return permission_checker


# Type aliases for admin dependency injection
CurrentAdmin = Annotated[AdminUser, Depends(get_current_admin)]
CurrentAdminPayload = Annotated[dict, Depends(get_current_admin_payload)]
