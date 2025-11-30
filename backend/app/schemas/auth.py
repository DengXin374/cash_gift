"""Pydantic schemas for authentication."""
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class WechatLoginRequest(BaseModel):
    """Request schema for WeChat login."""
    code: str = Field(..., min_length=1, description="WeChat authorization code")


class TokenResponse(BaseModel):
    """Response schema for JWT tokens."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshTokenRequest(BaseModel):
    """Request schema for token refresh."""
    refresh_token: str = Field(..., min_length=1)


class UserInfo(BaseModel):
    """User information response schema."""
    id: int
    openid: str
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime
    
    model_config = {"from_attributes": True}


class WechatLoginResponse(BaseModel):
    """Response schema for WeChat login."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserInfo


class WechatSessionResponse(BaseModel):
    """WeChat code2session API response."""
    openid: str
    session_key: str
    unionid: Optional[str] = None
    errcode: Optional[int] = None
    errmsg: Optional[str] = None
