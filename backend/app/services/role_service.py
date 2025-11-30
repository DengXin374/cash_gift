"""Role management service for RBAC."""
from typing import Optional, List

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import Role, AdminUser


class RoleService:
    """Service for managing roles and permissions."""
    
    def __init__(self, db: AsyncSession):
        """Initialize role service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_role_by_id(self, role_id: int) -> Optional[Role]:
        """Get role by ID.
        
        Args:
            role_id: Role ID
            
        Returns:
            Role if found, None otherwise
        """
        result = await self.db.execute(
            select(Role).where(Role.id == role_id)
        )
        return result.scalar_one_or_none()
    
    async def get_role_by_name(self, name: str) -> Optional[Role]:
        """Get role by name.
        
        Args:
            name: Role name
            
        Returns:
            Role if found, None otherwise
        """
        result = await self.db.execute(
            select(Role).where(Role.name == name)
        )
        return result.scalar_one_or_none()
    
    async def list_roles(
        self,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[List[Role], int]:
        """List all roles with pagination.
        
        Args:
            page: Page number (1-indexed)
            page_size: Number of items per page
            
        Returns:
            Tuple of (roles list, total count)
        """
        # Get total count
        count_result = await self.db.execute(
            select(func.count()).select_from(Role)
        )
        total = count_result.scalar() or 0
        
        # Get paginated roles
        offset = (page - 1) * page_size
        result = await self.db.execute(
            select(Role)
            .order_by(Role.id)
            .offset(offset)
            .limit(page_size)
        )
        roles = list(result.scalars().all())
        
        return roles, total
    
    async def create_role(
        self,
        name: str,
        description: Optional[str] = None,
        permissions: Optional[List[str]] = None,
    ) -> Role:
        """Create a new role.
        
        Args:
            name: Role name (unique)
            description: Role description
            permissions: List of permission strings
            
        Returns:
            Newly created Role
        """
        role = Role(
            name=name,
            description=description,
            permissions=permissions or [],
        )
        self.db.add(role)
        await self.db.flush()
        await self.db.refresh(role)
        return role
    
    async def update_role(
        self,
        role: Role,
        name: Optional[str] = None,
        description: Optional[str] = None,
        permissions: Optional[List[str]] = None,
    ) -> Role:
        """Update a role.
        
        Args:
            role: Role to update
            name: New role name (optional)
            description: New description (optional)
            permissions: New permissions list (optional)
            
        Returns:
            Updated Role
        """
        if name is not None:
            role.name = name
        if description is not None:
            role.description = description
        if permissions is not None:
            role.permissions = permissions
        
        await self.db.flush()
        await self.db.refresh(role)
        return role
    
    async def delete_role(self, role: Role) -> None:
        """Delete a role.
        
        Note: Admin users with this role will have their role_id set to NULL.
        
        Args:
            role: Role to delete
        """
        await self.db.delete(role)
        await self.db.flush()
    
    async def assign_role_to_admin(
        self,
        admin: AdminUser,
        role_id: Optional[int],
    ) -> AdminUser:
        """Assign a role to an admin user.
        
        Args:
            admin: Admin user to update
            role_id: Role ID to assign (None to remove role)
            
        Returns:
            Updated AdminUser
        """
        admin.role_id = role_id
        await self.db.flush()
        await self.db.refresh(admin)
        return admin
    
    def get_admin_permissions(self, admin: AdminUser) -> List[str]:
        """Get all permissions for an admin user.
        
        Args:
            admin: Admin user
            
        Returns:
            List of permission strings
        """
        if admin.role and admin.role.permissions:
            return admin.role.permissions
        return []
    
    def has_permission(self, admin: AdminUser, permission: str) -> bool:
        """Check if admin has a specific permission.
        
        Args:
            admin: Admin user
            permission: Permission string to check
            
        Returns:
            True if admin has the permission, False otherwise
        """
        permissions = self.get_admin_permissions(admin)
        return permission in permissions
    
    def has_any_permission(self, admin: AdminUser, permissions: List[str]) -> bool:
        """Check if admin has any of the specified permissions.
        
        Args:
            admin: Admin user
            permissions: List of permission strings to check
            
        Returns:
            True if admin has at least one permission, False otherwise
        """
        admin_permissions = self.get_admin_permissions(admin)
        return any(p in admin_permissions for p in permissions)
    
    def has_all_permissions(self, admin: AdminUser, permissions: List[str]) -> bool:
        """Check if admin has all of the specified permissions.
        
        Args:
            admin: Admin user
            permissions: List of permission strings to check
            
        Returns:
            True if admin has all permissions, False otherwise
        """
        admin_permissions = self.get_admin_permissions(admin)
        return all(p in admin_permissions for p in permissions)
