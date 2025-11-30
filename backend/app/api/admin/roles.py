"""Role management API routes."""
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_permissions
from app.models.admin import AdminUser
from app.services.role_service import RoleService
from app.schemas.admin import (
    RoleCreate,
    RoleUpdate,
    RoleInfo,
    RoleListResponse,
    Permission,
)


router = APIRouter(prefix="/admin/roles", tags=["Role Management"])


@router.get("", response_model=RoleListResponse)
async def list_roles(
    db: Annotated[AsyncSession, Depends(get_db)],
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_VIEW))],
    page: int = 1,
    page_size: int = 20,
):
    """List all roles with pagination.
    
    Args:
        db: Database session
        admin: Current admin (must have role:view permission)
        page: Page number
        page_size: Items per page
        
    Returns:
        RoleListResponse with roles and total count
    """
    role_service = RoleService(db)
    roles, total = await role_service.list_roles(page=page, page_size=page_size)
    
    return RoleListResponse(
        items=[
            RoleInfo(
                id=role.id,
                name=role.name,
                description=role.description,
                permissions=role.permissions or [],
                created_at=role.created_at,
            )
            for role in roles
        ],
        total=total,
    )


@router.get("/{role_id}", response_model=RoleInfo)
async def get_role(
    role_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_VIEW))],
):
    """Get a specific role by ID.
    
    Args:
        role_id: Role ID
        db: Database session
        admin: Current admin (must have role:view permission)
        
    Returns:
        RoleInfo with role details
        
    Raises:
        HTTPException: 404 if role not found
    """
    role_service = RoleService(db)
    role = await role_service.get_role_by_id(role_id)
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    return RoleInfo(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions or [],
        created_at=role.created_at,
    )


@router.post("", response_model=RoleInfo, status_code=status.HTTP_201_CREATED)
async def create_role(
    request: RoleCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_CREATE))],
):
    """Create a new role.
    
    Args:
        request: Role creation data
        db: Database session
        admin: Current admin (must have role:create permission)
        
    Returns:
        RoleInfo with created role details
        
    Raises:
        HTTPException: 400 if role name already exists
    """
    role_service = RoleService(db)
    
    # Check if role name already exists
    existing = await role_service.get_role_by_name(request.name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Role name already exists",
        )
    
    role = await role_service.create_role(
        name=request.name,
        description=request.description,
        permissions=request.permissions,
    )
    
    await db.commit()
    
    return RoleInfo(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions or [],
        created_at=role.created_at,
    )


@router.put("/{role_id}", response_model=RoleInfo)
async def update_role(
    role_id: int,
    request: RoleUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_UPDATE))],
):
    """Update a role.
    
    Args:
        role_id: Role ID
        request: Role update data
        db: Database session
        admin: Current admin (must have role:update permission)
        
    Returns:
        RoleInfo with updated role details
        
    Raises:
        HTTPException: 404 if role not found
        HTTPException: 400 if new name already exists
    """
    role_service = RoleService(db)
    role = await role_service.get_role_by_id(role_id)
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    # Check if new name conflicts with existing role
    if request.name and request.name != role.name:
        existing = await role_service.get_role_by_name(request.name)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Role name already exists",
            )
    
    role = await role_service.update_role(
        role=role,
        name=request.name,
        description=request.description,
        permissions=request.permissions,
    )
    
    await db.commit()
    
    return RoleInfo(
        id=role.id,
        name=role.name,
        description=role.description,
        permissions=role.permissions or [],
        created_at=role.created_at,
    )


@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_DELETE))],
):
    """Delete a role.
    
    Note: Admin users with this role will have their role_id set to NULL.
    
    Args:
        role_id: Role ID
        db: Database session
        admin: Current admin (must have role:delete permission)
        
    Raises:
        HTTPException: 404 if role not found
    """
    role_service = RoleService(db)
    role = await role_service.get_role_by_id(role_id)
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Role not found",
        )
    
    await role_service.delete_role(role)
    await db.commit()


@router.get("/permissions/all", response_model=list[str])
async def list_all_permissions(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.ROLE_VIEW))],
):
    """List all available permissions.
    
    Args:
        admin: Current admin (must have role:view permission)
        
    Returns:
        List of all permission strings
    """
    return Permission.ALL_PERMISSIONS
