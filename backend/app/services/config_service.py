"""System configuration service for managing AI, OCR, and system settings.

This service implements CRUD operations for system configurations as specified
in Requirements 13.1, 13.2, and 13.3:
- 13.1: Admin updates AI model settings -> apply to subsequent AI requests
- 13.2: Admin updates OCR service config -> use new config for image processing
- 13.3: Configuration changes are saved -> log change with admin ID and timestamp
"""
from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.admin import SystemConfig
from app.schemas.config import (
    ConfigKey,
    ConfigCreate,
    ConfigUpdate,
    ConfigInfo,
    AIModelConfig,
    AIModelConfigResponse,
)


class ConfigService:
    """Service for managing system configurations.
    
    Provides CRUD operations for system configurations including
    AI model settings, OCR service settings, and general system parameters.
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize config service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_config_by_key(self, config_key: str) -> Optional[SystemConfig]:
        """Get a configuration by its key.
        
        Args:
            config_key: The configuration key to look up
            
        Returns:
            SystemConfig if found, None otherwise
        """
        result = await self.db.execute(
            select(SystemConfig).where(SystemConfig.config_key == config_key)
        )
        return result.scalar_one_or_none()
    
    async def get_config_value(self, config_key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a configuration value by key.
        
        Args:
            config_key: The configuration key
            default: Default value if config not found
            
        Returns:
            Configuration value or default
        """
        config = await self.get_config_by_key(config_key)
        if config is None:
            return default
        return config.config_value
    
    async def get_all_configs(self) -> List[SystemConfig]:
        """Get all system configurations.
        
        Returns:
            List of all SystemConfig records
        """
        result = await self.db.execute(
            select(SystemConfig).order_by(SystemConfig.config_key)
        )
        return list(result.scalars().all())
    
    async def get_configs_by_prefix(self, prefix: str) -> List[SystemConfig]:
        """Get all configurations with keys starting with a prefix.
        
        Args:
            prefix: Key prefix to filter by (e.g., 'ai.' for AI settings)
            
        Returns:
            List of matching SystemConfig records
        """
        result = await self.db.execute(
            select(SystemConfig)
            .where(SystemConfig.config_key.like(f"{prefix}%"))
            .order_by(SystemConfig.config_key)
        )
        return list(result.scalars().all())

    
    async def create_config(
        self,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
        admin_id: Optional[int] = None,
    ) -> SystemConfig:
        """Create a new configuration entry.
        
        Args:
            config_key: Unique configuration key
            config_value: Configuration value
            description: Description of the configuration
            admin_id: ID of admin creating the config
            
        Returns:
            Newly created SystemConfig
            
        Raises:
            ValueError: If config_key already exists
        """
        existing = await self.get_config_by_key(config_key)
        if existing:
            raise ValueError(f"Configuration key '{config_key}' already exists")
        
        config = SystemConfig(
            config_key=config_key,
            config_value=config_value,
            description=description,
            updated_by=admin_id,
            updated_at=datetime.utcnow(),
        )
        self.db.add(config)
        await self.db.flush()
        await self.db.refresh(config)
        return config
    
    async def update_config(
        self,
        config_key: str,
        config_value: Optional[str] = None,
        description: Optional[str] = None,
        admin_id: Optional[int] = None,
    ) -> SystemConfig:
        """Update an existing configuration or create if not exists.
        
        This implements Requirement 13.3: log change with admin ID and timestamp.
        
        Args:
            config_key: Configuration key to update
            config_value: New configuration value
            description: New description (optional)
            admin_id: ID of admin making the change
            
        Returns:
            Updated or created SystemConfig
        """
        config = await self.get_config_by_key(config_key)
        
        if config is None:
            # Create new config if doesn't exist
            return await self.create_config(
                config_key=config_key,
                config_value=config_value,
                description=description,
                admin_id=admin_id,
            )
        
        # Update existing config
        if config_value is not None:
            config.config_value = config_value
        if description is not None:
            config.description = description
        
        # Log the change with admin ID and timestamp (Requirement 13.3)
        config.updated_by = admin_id
        config.updated_at = datetime.utcnow()
        
        await self.db.flush()
        await self.db.refresh(config)
        return config
    
    async def delete_config(self, config_key: str) -> bool:
        """Delete a configuration by key.
        
        Args:
            config_key: Configuration key to delete
            
        Returns:
            True if deleted, False if not found
        """
        config = await self.get_config_by_key(config_key)
        if config is None:
            return False
        
        await self.db.delete(config)
        await self.db.flush()
        return True
    
    async def batch_update_configs(
        self,
        configs: List[ConfigCreate],
        admin_id: Optional[int] = None,
    ) -> List[SystemConfig]:
        """Batch update multiple configurations.
        
        Args:
            configs: List of configurations to update
            admin_id: ID of admin making the changes
            
        Returns:
            List of updated SystemConfig records
        """
        updated_configs = []
        for config_data in configs:
            config = await self.update_config(
                config_key=config_data.config_key,
                config_value=config_data.config_value,
                description=config_data.description,
                admin_id=admin_id,
            )
            updated_configs.append(config)
        return updated_configs

    
    # ============ AI Model Configuration Methods ============
    # Implements Requirement 13.1: Apply new AI settings to subsequent requests
    
    async def get_ai_model_config(self) -> AIModelConfigResponse:
        """Get AI model configuration.
        
        Returns configuration for AI service with sensitive fields masked.
        Implements Requirement 13.1.
        
        Returns:
            AIModelConfigResponse with current AI settings
        """
        configs = await self.get_configs_by_prefix("ai.model.")
        config_dict = {c.config_key: c.config_value for c in configs}
        
        api_key = config_dict.get(ConfigKey.AI_MODEL_API_KEY)
        
        return AIModelConfigResponse(
            model_name=config_dict.get(ConfigKey.AI_MODEL_NAME),
            api_key_set=bool(api_key and api_key.strip()),
            base_url=config_dict.get(ConfigKey.AI_MODEL_BASE_URL),
            temperature=float(config_dict[ConfigKey.AI_MODEL_TEMPERATURE]) 
                if config_dict.get(ConfigKey.AI_MODEL_TEMPERATURE) else None,
            max_tokens=int(config_dict[ConfigKey.AI_MODEL_MAX_TOKENS]) 
                if config_dict.get(ConfigKey.AI_MODEL_MAX_TOKENS) else None,
            timeout=int(config_dict[ConfigKey.AI_MODEL_TIMEOUT]) 
                if config_dict.get(ConfigKey.AI_MODEL_TIMEOUT) else None,
        )
    
    async def update_ai_model_config(
        self,
        config: AIModelConfig,
        admin_id: Optional[int] = None,
    ) -> AIModelConfigResponse:
        """Update AI model configuration.
        
        Implements Requirement 13.1: Apply new settings to subsequent AI requests.
        
        Args:
            config: New AI model configuration
            admin_id: ID of admin making the change
            
        Returns:
            Updated AIModelConfigResponse
        """
        if config.model_name is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_NAME, config.model_name, 
                "AI model name", admin_id
            )
        
        if config.api_key is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_API_KEY, config.api_key,
                "AI service API key", admin_id
            )
        
        if config.base_url is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_BASE_URL, config.base_url,
                "AI service base URL", admin_id
            )
        
        if config.temperature is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_TEMPERATURE, str(config.temperature),
                "AI model temperature (0-2)", admin_id
            )
        
        if config.max_tokens is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_MAX_TOKENS, str(config.max_tokens),
                "AI model max tokens", admin_id
            )
        
        if config.timeout is not None:
            await self.update_config(
                ConfigKey.AI_MODEL_TIMEOUT, str(config.timeout),
                "AI request timeout in seconds", admin_id
            )
        
        return await self.get_ai_model_config()
    
    async def get_ai_config_for_service(self) -> Dict[str, Any]:
        """Get AI configuration values for use by AI service.
        
        Returns actual values (including sensitive ones) for internal use.
        
        Returns:
            Dictionary with AI configuration values
        """
        configs = await self.get_configs_by_prefix("ai.model.")
        config_dict = {c.config_key: c.config_value for c in configs}
        
        return {
            "model_name": config_dict.get(ConfigKey.AI_MODEL_NAME),
            "api_key": config_dict.get(ConfigKey.AI_MODEL_API_KEY),
            "base_url": config_dict.get(ConfigKey.AI_MODEL_BASE_URL),
            "temperature": float(config_dict[ConfigKey.AI_MODEL_TEMPERATURE]) 
                if config_dict.get(ConfigKey.AI_MODEL_TEMPERATURE) else None,
            "max_tokens": int(config_dict[ConfigKey.AI_MODEL_MAX_TOKENS]) 
                if config_dict.get(ConfigKey.AI_MODEL_MAX_TOKENS) else None,
            "timeout": int(config_dict[ConfigKey.AI_MODEL_TIMEOUT]) 
                if config_dict.get(ConfigKey.AI_MODEL_TIMEOUT) else None,
        }

    
    # ============ OCR Service Configuration Methods ============
    # ============ Helper Methods ============
    
    def to_config_info(self, config: SystemConfig) -> ConfigInfo:
        """Convert SystemConfig to ConfigInfo response schema.
        
        Masks sensitive values in the response.
        
        Args:
            config: SystemConfig database model
            
        Returns:
            ConfigInfo response schema
        """
        is_sensitive = config.config_key in ConfigKey.SENSITIVE_KEYS
        
        # Mask sensitive values
        display_value = config.config_value
        if is_sensitive and display_value:
            # Show only last 4 characters for sensitive values
            if len(display_value) > 4:
                display_value = "*" * (len(display_value) - 4) + display_value[-4:]
            else:
                display_value = "****"
        
        return ConfigInfo(
            id=config.id,
            config_key=config.config_key,
            config_value=display_value,
            description=config.description,
            updated_by=config.updated_by,
            updated_at=config.updated_at,
            is_sensitive=is_sensitive,
        )
    
    async def get_config_count(self) -> int:
        """Get total count of configurations.
        
        Returns:
            Total number of configuration entries
        """
        result = await self.db.execute(
            select(func.count(SystemConfig.id))
        )
        return result.scalar() or 0
