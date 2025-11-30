"""Admin authentication API routes."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import (
    create_admin_token_pair,
    verify_admin_refresh_token,
    TokenExpiredError,
    TokenInvalidError,
)
from app.core.deps import CurrentAdmin, get_current_admin
from app.services.admin_auth_service import AdminAuthService
from app.services.role_service import RoleService
from app.schemas.admin import (
    AdminLoginRequest,
    AdminLoginResponse,
    AdminTokenResponse,
    AdminRefreshTokenRequest,
    AdminInfo,
)


router = APIRouter(prefix="/admin/auth", tags=["Admin Authentication"])


@router.post("/login", response_model=AdminLoginResponse)
async def admin_login(
    request: AdminLoginRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Admin login with username and password.
    
    Args:
        request: Login credentials
        db: Database session
        
    Returns:
        AdminLoginResponse with tokens and admin info
        
    Raises:
        HTTPException: 401 if credentials are invalid
    """
    auth_service = AdminAuthService(db)
    admin = await auth_service.login(request.username, request.password)
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    # Get role info and permissions
    role_service = RoleService(db)
    permissions = role_service.get_admin_permissions(admin)
    role_name = admin.role.name if admin.role else None
    
    # Create tokens
    access_token, refresh_token = create_admin_token_pair(
        admin_id=admin.id,
        role_name=role_name,
        permissions=permissions,
    )
    
    await db.commit()
    
    return AdminLoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        admin=AdminInfo(
            id=admin.id,
            username=admin.username,
            nickname=admin.nickname,
            role_id=admin.role_id,
            role_name=role_name,
            permissions=permissions,
            status=admin.status,
            last_login_at=admin.last_login_at,
            created_at=admin.created_at,
        ),
    )


@router.post("/refresh", response_model=AdminTokenResponse)
async def refresh_admin_token(
    request: AdminRefreshTokenRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Refresh admin access token using refresh token.
    
    Args:
        request: Refresh token request
        db: Database session
        
    Returns:
        AdminTokenResponse with new tokens
        
    Raises:
        HTTPException: 401 if refresh token is invalid or expired
    """
    try:
        admin_id = verify_admin_refresh_token(request.refresh_token)
    except TokenExpiredError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has expired",
        )
    except TokenInvalidError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
        )
    
    # Get admin user
    auth_service = AdminAuthService(db)
    admin = await auth_service.get_admin_by_id(admin_id)
    
    if not admin:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin user not found",
        )
    
    if not admin.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin account is disabled",
        )
    
    # Get role info and permissions
    role_service = RoleService(db)
    permissions = role_service.get_admin_permissions(admin)
    role_name = admin.role.name if admin.role else None
    
    # Create new tokens
    access_token, refresh_token = create_admin_token_pair(
        admin_id=admin.id,
        role_name=role_name,
        permissions=permissions,
    )
    
    return AdminTokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get("/me", response_model=AdminInfo)
async def get_current_admin_info(
    admin: CurrentAdmin,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get current admin user information.
    
    Args:
        admin: Current authenticated admin
        db: Database session
        
    Returns:
        AdminInfo with current admin details
    """
    role_service = RoleService(db)
    permissions = role_service.get_admin_permissions(admin)
    role_name = admin.role.name if admin.role else None
    
    return AdminInfo(
        id=admin.id,
        username=admin.username,
        nickname=admin.nickname,
        role_id=admin.role_id,
        role_name=role_name,
        permissions=permissions,
        status=admin.status,
        last_login_at=admin.last_login_at,
        created_at=admin.created_at,
    )
