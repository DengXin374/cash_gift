"""Pydantic schemas for system configuration management."""
from datetime import datetime
from typing import Optional, List, Any

from pydantic import BaseModel, Field


# ============ Configuration Key Constants ============

class ConfigKey:
    """Configuration key constants for system settings."""
    # AI Model Settings
    AI_MODEL_NAME = "ai.model.name"
    AI_MODEL_API_KEY = "ai.model.api_key"
    AI_MODEL_BASE_URL = "ai.model.base_url"
    AI_MODEL_TEMPERATURE = "ai.model.temperature"
    AI_MODEL_MAX_TOKENS = "ai.model.max_tokens"
    AI_MODEL_TIMEOUT = "ai.model.timeout"
    
    # System Settings
    SYSTEM_EXPORT_LINK_EXPIRY = "system.export_link_expiry_hours"
    SYSTEM_SHARE_CODE_EXPIRY = "system.share_code_expiry_hours"
    
    # All config keys grouped by category
    AI_KEYS = [
        AI_MODEL_NAME, AI_MODEL_API_KEY, AI_MODEL_BASE_URL,
        AI_MODEL_TEMPERATURE, AI_MODEL_MAX_TOKENS, AI_MODEL_TIMEOUT,
    ]
    
    SYSTEM_KEYS = [
        SYSTEM_EXPORT_LINK_EXPIRY, SYSTEM_SHARE_CODE_EXPIRY,
    ]
    
    # Sensitive keys that should be masked in responses
    SENSITIVE_KEYS = [
        AI_MODEL_API_KEY,
    ]


# ============ Configuration Schemas ============

class ConfigBase(BaseModel):
    """Base schema for configuration data."""
    config_key: str = Field(..., min_length=1, max_length=64, description="Configuration key")
    config_value: Optional[str] = Field(None, description="Configuration value")
    description: Optional[str] = Field(None, max_length=255, description="Configuration description")


class ConfigCreate(ConfigBase):
    """Schema for creating a new configuration."""
    pass


class ConfigUpdate(BaseModel):
    """Schema for updating a configuration."""
    config_value: Optional[str] = Field(None, description="New configuration value")
    description: Optional[str] = Field(None, max_length=255, description="New description")


class ConfigInfo(ConfigBase):
    """Configuration information response schema."""
    id: int
    updated_by: Optional[int] = None
    updated_at: datetime
    is_sensitive: bool = False
    
    model_config = {"from_attributes": True}


class ConfigListResponse(BaseModel):
    """Response schema for configuration list."""
    items: List[ConfigInfo]
    total: int


class ConfigBatchUpdate(BaseModel):
    """Schema for batch updating configurations."""
    configs: List[ConfigCreate] = Field(..., min_length=1, description="List of configs to update")


class ConfigBatchUpdateResponse(BaseModel):
    """Response schema for batch configuration update."""
    updated_count: int
    configs: List[ConfigInfo]


# ============ AI Model Configuration Schemas ============

class AIModelConfig(BaseModel):
    """Schema for AI model configuration."""
    model_name: Optional[str] = Field(None, description="AI model name (e.g., moonshot-v1-8k)")
    api_key: Optional[str] = Field(None, description="API key for AI service")
    base_url: Optional[str] = Field(None, description="Base URL for AI API")
    temperature: Optional[float] = Field(None, ge=0, le=2, description="Model temperature (0-2)")
    max_tokens: Optional[int] = Field(None, ge=1, le=32000, description="Max tokens for response")
    timeout: Optional[int] = Field(None, ge=1, le=300, description="Request timeout in seconds")


class AIModelConfigResponse(BaseModel):
    """Response schema for AI model configuration."""
    model_name: Optional[str] = None
    api_key_set: bool = False  # Only indicate if key is set, don't expose actual key
    base_url: Optional[str] = None
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None
    timeout: Optional[int] = None


# ============ Configuration Change Log Schema ============

class ConfigChangeLog(BaseModel):
    """Schema for configuration change log entry."""
    config_key: str
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    changed_by: int
    changed_at: datetime
