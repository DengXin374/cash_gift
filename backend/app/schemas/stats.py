"""Pydantic schemas for statistics."""
from datetime import date
from decimal import Decimal
from typing import Optional, List

from pydantic import BaseModel, Field


class StatsSummary(BaseModel):
    """Summary statistics response."""
    total_income: Decimal = Field(..., description="Total income amount")
    total_expense: Decimal = Field(..., description="Total expense amount")
    net_balance: Decimal = Field(..., description="Net balance (income - expense)")
    record_count: int = Field(..., description="Total number of records")
    period: str = Field(..., description="Period description (year/month/all)")


class MonthlyTrend(BaseModel):
    """Monthly trend data point."""
    month: str = Field(..., description="Month in YYYY-MM format")
    income: Decimal = Field(..., description="Total income for the month")
    expense: Decimal = Field(..., description="Total expense for the month")


class MonthlyTrendResponse(BaseModel):
    """Monthly trend response."""
    trends: List[MonthlyTrend] = Field(default_factory=list)


class EventDistribution(BaseModel):
    """Event type distribution data point."""
    event_type: str = Field(..., description="Event type name")
    amount: Decimal = Field(..., description="Total amount for this event type")
    percentage: float = Field(..., description="Percentage of total")


class EventDistributionResponse(BaseModel):
    """Event distribution response."""
    distribution: List[EventDistribution] = Field(default_factory=list)


class TopContact(BaseModel):
    """Top contact by transaction amount."""
    contact_id: int = Field(..., description="Contact ID")
    contact_name: str = Field(..., description="Contact name")
    total_amount: Decimal = Field(..., description="Total transaction amount")
    record_count: int = Field(..., description="Number of transactions")


class TopContactsResponse(BaseModel):
    """Top contacts response."""
    contacts: List[TopContact] = Field(default_factory=list)


class ContactBalance(BaseModel):
    """Contact balance statistics."""
    contact_id: int = Field(..., description="Contact ID")
    contact_name: str = Field(..., description="Contact name")
    total_income: Decimal = Field(..., description="Total income from this contact")
    total_expense: Decimal = Field(..., description="Total expense to this contact")
    net_balance: Decimal = Field(..., description="Net balance with this contact")
    record_count: int = Field(..., description="Number of transactions")


class StatsQueryParams(BaseModel):
    """Common query parameters for stats endpoints."""
    start_date: Optional[date] = Field(None, description="Start date filter")
    end_date: Optional[date] = Field(None, description="End date filter")
    direction: Optional[int] = Field(None, ge=-1, le=1, description="Direction filter (1=income, -1=expense)")
