"""Admin authentication service for backend management system."""
from datetime import datetime
from typing import Optional

from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.admin import AdminUser, Role


# Password hashing context
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class AdminAuthService:
    """Service for handling admin authentication and authorization."""
    
    def __init__(self, db: AsyncSession):
        """Initialize admin auth service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a password using bcrypt.
        
        Args:
            password: Plain text password
            
        Returns:
            Hashed password string
        """
        return pwd_context.hash(password)
    
    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash.
        
        Args:
            plain_password: Plain text password to verify
            hashed_password: Hashed password to compare against
            
        Returns:
            True if password matches, False otherwise
        """
        return pwd_context.verify(plain_password, hashed_password)

    async def get_admin_by_username(self, username: str) -> Optional[AdminUser]:
        """Get admin user by username.
        
        Args:
            username: Admin username
            
        Returns:
            AdminUser if found, None otherwise
        """
        result = await self.db.execute(
            select(AdminUser)
            .options(selectinload(AdminUser.role))
            .where(AdminUser.username == username)
        )
        return result.scalar_one_or_none()
    
    async def get_admin_by_id(self, admin_id: int) -> Optional[AdminUser]:
        """Get admin user by ID.
        
        Args:
            admin_id: Admin user ID
            
        Returns:
            AdminUser if found, None otherwise
        """
        result = await self.db.execute(
            select(AdminUser)
            .options(selectinload(AdminUser.role))
            .where(AdminUser.id == admin_id)
        )
        return result.scalar_one_or_none()
    
    async def authenticate(self, username: str, password: str) -> Optional[AdminUser]:
        """Authenticate admin user with username and password.
        
        Args:
            username: Admin username
            password: Plain text password
            
        Returns:
            AdminUser if authentication successful, None otherwise
        """
        admin = await self.get_admin_by_username(username)
        
        if not admin:
            return None
        
        if not self.verify_password(password, admin.password_hash):
            return None
        
        if not admin.is_active:
            return None
        
        return admin
    
    async def update_last_login(self, admin: AdminUser) -> AdminUser:
        """Update admin's last login timestamp.
        
        Args:
            admin: Admin user to update
            
        Returns:
            Updated AdminUser
        """
        admin.last_login_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(admin)
        return admin
    
    async def login(self, username: str, password: str) -> Optional[AdminUser]:
        """Handle admin login flow.
        
        Authenticates admin and updates last login time.
        
        Args:
            username: Admin username
            password: Plain text password
            
        Returns:
            AdminUser if login successful, None otherwise
        """
        admin = await self.authenticate(username, password)
        
        if admin:
            admin = await self.update_last_login(admin)
        
        return admin
    
    async def create_admin(
        self,
        username: str,
        password: str,
        nickname: Optional[str] = None,
        role_id: Optional[int] = None,
    ) -> AdminUser:
        """Create a new admin user.
        
        Args:
            username: Admin username (unique)
            password: Plain text password
            nickname: Display name (optional)
            role_id: Role ID to assign (optional)
            
        Returns:
            Newly created AdminUser
        """
        admin = AdminUser(
            username=username,
            password_hash=self.hash_password(password),
            nickname=nickname,
            role_id=role_id,
            status=1,
        )
        self.db.add(admin)
        await self.db.flush()
        await self.db.refresh(admin)
        return admin
    
    async def update_admin_password(
        self,
        admin: AdminUser,
        new_password: str,
    ) -> AdminUser:
        """Update admin user's password.
        
        Args:
            admin: Admin user to update
            new_password: New plain text password
            
        Returns:
            Updated AdminUser
        """
        admin.password_hash = self.hash_password(new_password)
        admin.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(admin)
        return admin
    
    async def update_admin_status(
        self,
        admin: AdminUser,
        status: int,
    ) -> AdminUser:
        """Update admin user's status.
        
        Args:
            admin: Admin user to update
            status: New status (1=active, 0=disabled)
            
        Returns:
            Updated AdminUser
        """
        admin.status = status
        admin.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(admin)
        return admin
