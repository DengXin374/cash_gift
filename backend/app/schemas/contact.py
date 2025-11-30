"""Contact schemas for API request/response validation."""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field, ConfigDict


class ContactBase(BaseModel):
    """Base schema for contact data."""
    name: str = Field(..., min_length=1, max_length=64, description="Contact name")
    relation_type: Optional[str] = Field(None, max_length=32, description="Relationship type")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    note: Optional[str] = Field(None, max_length=255, description="Additional notes")


class CreateContactRequest(ContactBase):
    """Request schema for creating a contact."""
    pass


class UpdateContactRequest(BaseModel):
    """Request schema for updating a contact."""
    name: Optional[str] = Field(None, min_length=1, max_length=64, description="Contact name")
    relation_type: Optional[str] = Field(None, max_length=32, description="Relationship type")
    phone: Optional[str] = Field(None, max_length=20, description="Phone number")
    note: Optional[str] = Field(None, max_length=255, description="Additional notes")


class ContactResponse(ContactBase):
    """Response schema for a single contact."""
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime


class ContactWithStats(ContactResponse):
    """Contact response with transaction statistics."""
    total_income: Decimal = Field(default=Decimal("0.00"), description="Total income from this contact")
    total_expense: Decimal = Field(default=Decimal("0.00"), description="Total expense to this contact")
    net_balance: Decimal = Field(default=Decimal("0.00"), description="Net balance (income - expense)")
    record_count: int = Field(default=0, description="Total number of records")


class ContactListRequest(BaseModel):
    """Request schema for listing contacts."""
    page: int = Field(default=1, ge=1, description="Page number")
    page_size: int = Field(default=20, ge=1, le=100, description="Items per page")
    name: Optional[str] = Field(None, description="Filter by name (partial match)")
    relation_type: Optional[str] = Field(None, description="Filter by relation type")


class ContactListResponse(BaseModel):
    """Response schema for contact list."""
    items: List[ContactWithStats]
    total: int
    page: int
    page_size: int
    pages: int


class MergeContactsRequest(BaseModel):
    """Request schema for merging contacts."""
    source_ids: List[int] = Field(..., min_length=1, description="IDs of contacts to merge from")
    target_id: int = Field(..., description="ID of contact to merge into")
