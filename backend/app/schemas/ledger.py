"""Pydantic schemas for ledger records."""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field, field_validator


class ParsedRecord(BaseModel):
    """Parsed record from natural language input.
    
    Attributes:
        contact_name: Name of the contact
        direction: Transaction direction (1=income, -1=expense)
        amount: Transaction amount
        event_type: Type of event (e.g., 结婚, 满月, 生日)
        event_date: Date of the event
        remark: Optional notes
        confidence: AI parsing confidence score (0-1)
    """
    contact_name: str = Field(..., min_length=1, max_length=64)
    direction: int = Field(..., ge=-1, le=1)
    amount: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    event_type: str = Field(..., min_length=1, max_length=32)
    event_date: date
    remark: Optional[str] = Field(None, max_length=255)
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)
    
    @field_validator("direction")
    @classmethod
    def validate_direction(cls, v: int) -> int:
        """Validate direction is either 1 or -1."""
        if v not in (1, -1):
            raise ValueError("Direction must be 1 (income) or -1 (expense)")
        return v
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "contact_name": "张三",
                    "direction": -1,
                    "amount": "500.00",
                    "event_type": "结婚",
                    "event_date": "2025-01-15",
                    "remark": "同事婚礼",
                    "confidence": 0.95
                }
            ]
        }
    }


class CreateRecordRequest(BaseModel):
    """Request schema for creating a ledger record."""
    contact_id: Optional[int] = None
    contact_name: str = Field(..., min_length=1, max_length=64)
    direction: int = Field(..., ge=-1, le=1)
    amount: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    event_type: str = Field(..., min_length=1, max_length=32)
    event_date: date
    remark: Optional[str] = Field(None, max_length=255)
    channel: str = Field(default="manual", max_length=32)
    
    @field_validator("direction")
    @classmethod
    def validate_direction(cls, v: int) -> int:
        """Validate direction is either 1 or -1."""
        if v not in (1, -1):
            raise ValueError("Direction must be 1 (income) or -1 (expense)")
        return v


class UpdateRecordRequest(BaseModel):
    """Request schema for updating a ledger record."""
    contact_id: Optional[int] = None
    contact_name: Optional[str] = Field(None, min_length=1, max_length=64)
    direction: Optional[int] = Field(None, ge=-1, le=1)
    amount: Optional[Decimal] = Field(None, gt=0, max_digits=10, decimal_places=2)
    event_type: Optional[str] = Field(None, min_length=1, max_length=32)
    event_date: Optional[date] = None
    remark: Optional[str] = Field(None, max_length=255)
    
    @field_validator("direction")
    @classmethod
    def validate_direction(cls, v: Optional[int]) -> Optional[int]:
        """Validate direction is either 1 or -1."""
        if v is not None and v not in (1, -1):
            raise ValueError("Direction must be 1 (income) or -1 (expense)")
        return v


class LedgerRecordResponse(BaseModel):
    """Response schema for a ledger record."""
    id: int
    user_id: int
    contact_id: Optional[int]
    contact_name: str
    direction: int
    amount: Decimal
    event_type: str
    event_date: date
    channel: str
    remark: Optional[str]
    created_at: datetime
    updated_at: datetime
    
    model_config = {"from_attributes": True}


class RecordListRequest(BaseModel):
    """Request schema for listing records with filters."""
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    direction: Optional[int] = None
    event_type: Optional[str] = None
    contact_name: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None


class RecordListResponse(BaseModel):
    """Response schema for paginated record list."""
    items: List[LedgerRecordResponse]
    total: int
    page: int
    page_size: int
    pages: int


class ParseTextRequest(BaseModel):
    """Request schema for parsing natural language text."""
    text: str = Field(..., min_length=1, max_length=500)


class ParseTextResponse(BaseModel):
    """Response schema for parsed text result."""
    success: bool
    data: Optional[ParsedRecord] = None
    confidence: float = 0.0
    missing_fields: List[str] = Field(default_factory=list)
