"""Authentication API routes."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import CurrentUser, DbSession
from app.core.security import (
    create_token_pair,
    verify_refresh_token,
    TokenExpiredError,
    TokenInvalidError,
)
from app.schemas.auth import (
    WechatLoginRequest,
    WechatLoginResponse,
    RefreshTokenRequest,
    TokenResponse,
    UserInfo,
)
from app.services.auth_service import AuthService


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/wechat-login", response_model=WechatLoginResponse)
async def wechat_login(
    request: WechatLoginRequest,
    db: DbSession,
) -> WechatLoginResponse:
    """WeChat mini-program login endpoint.
    
    Exchanges WeChat authorization code for JWT tokens.
    Creates new user if first login, updates login time for existing users.
    
    Implements Requirements 1.1-1.5 and 10.3:
    - WeChat OAuth login flow
    - Disabled users cannot log in
    
    Args:
        request: WeChat login request with authorization code
        db: Database session
        
    Returns:
        WechatLoginResponse with tokens and user info
        
    Raises:
        HTTPException: 400 if WeChat API returns error
        HTTPException: 401 if user account is disabled
    """
    auth_service = AuthService(db)
    
    try:
        user, is_new = await auth_service.wechat_login(request.code)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    # Check if user is disabled (Requirement 10.3)
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled",
        )
    
    # Generate tokens
    access_token, refresh_token = create_token_pair(user.id)
    
    return WechatLoginResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=UserInfo.model_validate(user),
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    request: RefreshTokenRequest,
    db: DbSession,
) -> TokenResponse:
    """Refresh access token using refresh token.
    
    Args:
        request: Refresh token request
        db: Database session
        
    Returns:
        TokenResponse with new access and refresh tokens
        
    Raises:
        HTTPException: 401 if refresh token is invalid or expired
    """
    try:
        user_id = verify_refresh_token(request.refresh_token)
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
    
    # Verify user still exists and is active
    auth_service = AuthService(db)
    user = await auth_service.get_user_by_id(user_id)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found",
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account is disabled",
        )
    
    # Generate new tokens
    access_token, refresh_token = create_token_pair(user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
    )


@router.get("/me", response_model=UserInfo)
async def get_current_user_info(
    current_user: CurrentUser,
) -> UserInfo:
    """Get current authenticated user's information.
    
    Args:
        current_user: Current authenticated user from token
        
    Returns:
        UserInfo with user details
    """
    return UserInfo.model_validate(current_user)
