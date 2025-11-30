"""Admin API routes for system configuration management.

Implements Requirements 13.1, 13.2, and 13.3:
- 13.1: Admin updates AI model settings -> apply to subsequent AI requests
- 13.2: Admin updates OCR service config -> use new config for image processing
- 13.3: Configuration changes are saved -> log change with admin ID and timestamp
"""
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import require_permissions
from app.models.admin import AdminUser
from app.schemas.admin import Permission
from app.schemas.config import (
    ConfigInfo,
    ConfigListResponse,
    ConfigCreate,
    ConfigUpdate,
    ConfigBatchUpdate,
    ConfigBatchUpdateResponse,
    AIModelConfig,
    AIModelConfigResponse,
)
from app.services.config_service import ConfigService


router = APIRouter(prefix="/config", tags=["Admin - System Configuration"])


# ============ General Configuration Endpoints ============

@router.get(
    "",
    response_model=ConfigListResponse,
    summary="List all configurations",
    description="Get a list of all system configurations. Sensitive values are masked.",
)
async def list_configs(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    prefix: Optional[str] = Query(None, description="Filter by key prefix (e.g., 'ai.' or 'ocr.')"),
) -> ConfigListResponse:
    """List all system configurations.
    
    Requires CONFIG_VIEW permission.
    
    Args:
        admin: Current authenticated admin (with CONFIG_VIEW permission)
        db: Database session
        prefix: Optional key prefix to filter configurations
        
    Returns:
        ConfigListResponse with all configurations
    """
    service = ConfigService(db)
    
    if prefix:
        configs = await service.get_configs_by_prefix(prefix)
    else:
        configs = await service.get_all_configs()
    
    config_infos = [service.to_config_info(c) for c in configs]
    
    return ConfigListResponse(
        items=config_infos,
        total=len(config_infos),
    )


@router.get(
    "/{config_key:path}",
    response_model=ConfigInfo,
    summary="Get configuration by key",
    description="Get a specific configuration by its key. Sensitive values are masked.",
)
async def get_config(
    config_key: str,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConfigInfo:
    """Get a configuration by key.
    
    Requires CONFIG_VIEW permission.
    
    Args:
        config_key: Configuration key
        admin: Current authenticated admin (with CONFIG_VIEW permission)
        db: Database session
        
    Returns:
        ConfigInfo with configuration details
        
    Raises:
        HTTPException: 404 if configuration not found
    """
    service = ConfigService(db)
    config = await service.get_config_by_key(config_key)
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuration '{config_key}' not found",
        )
    
    return service.to_config_info(config)


@router.put(
    "/{config_key:path}",
    response_model=ConfigInfo,
    summary="Update configuration",
    description="Update a configuration value. Creates the configuration if it doesn't exist.",
)
async def update_config(
    config_key: str,
    config_update: ConfigUpdate,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_UPDATE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConfigInfo:
    """Update a configuration value.
    
    Implements Requirement 13.3: Log change with admin ID and timestamp.
    
    Requires CONFIG_UPDATE permission.
    
    Args:
        config_key: Configuration key
        config_update: New configuration value and description
        admin: Current authenticated admin (with CONFIG_UPDATE permission)
        db: Database session
        
    Returns:
        ConfigInfo with updated configuration
    """
    service = ConfigService(db)
    
    config = await service.update_config(
        config_key=config_key,
        config_value=config_update.config_value,
        description=config_update.description,
        admin_id=admin.id,
    )
    
    await db.commit()
    
    return service.to_config_info(config)


@router.post(
    "",
    response_model=ConfigInfo,
    summary="Create configuration",
    description="Create a new configuration entry.",
)
async def create_config(
    config_create: ConfigCreate,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_UPDATE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConfigInfo:
    """Create a new configuration.
    
    Requires CONFIG_UPDATE permission.
    
    Args:
        config_create: Configuration data
        admin: Current authenticated admin (with CONFIG_UPDATE permission)
        db: Database session
        
    Returns:
        ConfigInfo with created configuration
        
    Raises:
        HTTPException: 400 if configuration key already exists
    """
    service = ConfigService(db)
    
    try:
        config = await service.create_config(
            config_key=config_create.config_key,
            config_value=config_create.config_value,
            description=config_create.description,
            admin_id=admin.id,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    
    await db.commit()
    
    return service.to_config_info(config)


@router.delete(
    "/{config_key:path}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete configuration",
    description="Delete a configuration entry.",
)
async def delete_config(
    config_key: str,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_UPDATE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> None:
    """Delete a configuration.
    
    Requires CONFIG_UPDATE permission.
    
    Args:
        config_key: Configuration key to delete
        admin: Current authenticated admin (with CONFIG_UPDATE permission)
        db: Database session
        
    Raises:
        HTTPException: 404 if configuration not found
    """
    service = ConfigService(db)
    deleted = await service.delete_config(config_key)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Configuration '{config_key}' not found",
        )
    
    await db.commit()


@router.post(
    "/batch",
    response_model=ConfigBatchUpdateResponse,
    summary="Batch update configurations",
    description="Update multiple configurations at once.",
)
async def batch_update_configs(
    batch_update: ConfigBatchUpdate,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_UPDATE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ConfigBatchUpdateResponse:
    """Batch update multiple configurations.
    
    Requires CONFIG_UPDATE permission.
    
    Args:
        batch_update: List of configurations to update
        admin: Current authenticated admin (with CONFIG_UPDATE permission)
        db: Database session
        
    Returns:
        ConfigBatchUpdateResponse with updated configurations
    """
    service = ConfigService(db)
    
    updated_configs = await service.batch_update_configs(
        configs=batch_update.configs,
        admin_id=admin.id,
    )
    
    await db.commit()
    
    config_infos = [service.to_config_info(c) for c in updated_configs]
    
    return ConfigBatchUpdateResponse(
        updated_count=len(config_infos),
        configs=config_infos,
    )


# ============ AI Model Configuration Endpoints ============

@router.get(
    "/ai/model",
    response_model=AIModelConfigResponse,
    summary="Get AI model configuration",
    description="Get current AI model configuration. API key is masked.",
)
async def get_ai_model_config(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AIModelConfigResponse:
    """Get AI model configuration.
    
    Implements Requirement 13.1: View AI model settings.
    
    Requires CONFIG_VIEW permission.
    
    Args:
        admin: Current authenticated admin (with CONFIG_VIEW permission)
        db: Database session
        
    Returns:
        AIModelConfigResponse with current AI settings
    """
    service = ConfigService(db)
    return await service.get_ai_model_config()


@router.put(
    "/ai/model",
    response_model=AIModelConfigResponse,
    summary="Update AI model configuration",
    description="Update AI model configuration. Changes apply to subsequent AI requests.",
)
async def update_ai_model_config(
    config: AIModelConfig,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.CONFIG_UPDATE))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AIModelConfigResponse:
    """Update AI model configuration.
    
    Implements Requirement 13.1: Apply new settings to subsequent AI requests.
    
    Requires CONFIG_UPDATE permission.
    
    Args:
        config: New AI model configuration
        admin: Current authenticated admin (with CONFIG_UPDATE permission)
        db: Database session
        
    Returns:
        AIModelConfigResponse with updated AI settings
    """
    service = ConfigService(db)
    result = await service.update_ai_model_config(config, admin_id=admin.id)
    await db.commit()
    return result


# ============ OCR Service Configuration Endpoints ============


