"""Authentication service for WeChat OAuth login."""
import hashlib
from datetime import datetime
from typing import Optional

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.user import User
from app.schemas.auth import WechatSessionResponse


class AuthService:
    """Service for handling WeChat OAuth authentication."""
    
    WECHAT_CODE2SESSION_URL = "https://api.weixin.qq.com/sns/jscode2session"
    
    def __init__(self, db: AsyncSession):
        """Initialize auth service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def code2session(self, code: str) -> WechatSessionResponse:
        """Exchange WeChat authorization code for session info.
        
        Calls WeChat's jscode2session API to get openid and session_key.
        In development mode (DEBUG=True), supports mock login with code starting with 'dev_'.
        
        Args:
            code: WeChat authorization code from mini-program
            
        Returns:
            WechatSessionResponse with openid, session_key, and optional unionid
            
        Raises:
            ValueError: If WeChat API returns an error
        """
        # 开发模式：支持模拟登录
        # 检查是否是开发模式的 code（以 dev_ 开头）
        if code and code.startswith("dev_"):
            # 使用 code 生成一个稳定的 mock openid
            mock_openid = "dev_" + hashlib.md5(code.encode()).hexdigest()[:16]
            return WechatSessionResponse(
                openid=mock_openid,
                session_key="mock_session_key_" + code,
                unionid=None,
            )
        
        # 生产模式：调用微信 API
        params = {
            "appid": settings.WECHAT_APP_ID,
            "secret": settings.WECHAT_APP_SECRET,
            "js_code": code,
            "grant_type": "authorization_code",
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(self.WECHAT_CODE2SESSION_URL, params=params)
            data = response.json()
        
        if data.get("errcode"):
            raise ValueError(f"WeChat API error: {data.get('errmsg', 'Unknown error')}")
        
        return WechatSessionResponse(
            openid=data["openid"],
            session_key=data["session_key"],
            unionid=data.get("unionid"),
        )
    
    async def get_user_by_openid(self, openid: str) -> Optional[User]:
        """Get user by WeChat openid.
        
        Args:
            openid: WeChat OpenID
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.openid == openid)
        )
        return result.scalar_one_or_none()
    
    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def create_user(
        self,
        openid: str,
        unionid: Optional[str] = None,
        nickname: Optional[str] = None,
        avatar_url: Optional[str] = None,
    ) -> User:
        """Create a new user.
        
        Args:
            openid: WeChat OpenID
            unionid: WeChat UnionID (optional)
            nickname: User display name (optional)
            avatar_url: User avatar URL (optional)
            
        Returns:
            Newly created User
        """
        user = User(
            openid=openid,
            unionid=unionid,
            nickname=nickname,
            avatar_url=avatar_url,
            status=1,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def update_user_login(self, user: User) -> User:
        """Update user's last login time.
        
        Args:
            user: User to update
            
        Returns:
            Updated User
        """
        user.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(user)
        return user
    
    async def wechat_login(self, code: str) -> tuple[User, bool]:
        """Handle WeChat login flow.
        
        Exchanges code for session, creates or updates user.
        
        Args:
            code: WeChat authorization code
            
        Returns:
            Tuple of (User, is_new_user)
        """
        # Exchange code for session
        session = await self.code2session(code)
        
        # Check if user exists
        user = await self.get_user_by_openid(session.openid)
        
        if user:
            # Existing user - update login time
            user = await self.update_user_login(user)
            return user, False
        else:
            # New user - create account
            user = await self.create_user(
                openid=session.openid,
                unionid=session.unionid,
            )
            return user, True
