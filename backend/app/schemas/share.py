"""Share schemas for API request/response validation."""
from datetime import datetime
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


class CreateInviteResponse(BaseModel):
    """Response schema for creating a share invitation."""
    invite_code: str = Field(..., description="Unique invitation code")
    expires_at: datetime = Field(..., description="Expiration timestamp")


class AcceptInviteRequest(BaseModel):
    """Request schema for accepting a share invitation."""
    invite_code: str = Field(..., min_length=1, max_length=32, description="Invitation code")


class AcceptInviteResponse(BaseModel):
    """Response schema for accepting a share invitation."""
    success: bool = Field(..., description="Whether the invitation was accepted")
    message: str = Field(..., description="Result message")
    sharer_id: Optional[int] = Field(None, description="ID of the user who shared")
    sharer_nickname: Optional[str] = Field(None, description="Nickname of the user who shared")


class ShareRelationResponse(BaseModel):
    """Response schema for a share relation."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int = Field(..., description="Share relation ID")
    sharer_id: int = Field(..., description="ID of the user who shares data")
    sharer_nickname: Optional[str] = Field(None, description="Nickname of the sharer")
    viewer_id: int = Field(..., description="ID of the user who can view data")
    viewer_nickname: Optional[str] = Field(None, description="Nickname of the viewer")
    is_owner: bool = Field(..., description="Whether current user is the data owner")
    created_at: datetime = Field(..., description="Creation timestamp")


class ShareRelationListResponse(BaseModel):
    """Response schema for list of share relations."""
    items: List[ShareRelationResponse]
    total: int


class RevokeShareRequest(BaseModel):
    """Request schema for revoking a share relation."""
    relation_id: int = Field(..., description="ID of the share relation to revoke")
