"""Pydantic schemas for admin statistics.

Implements Requirements 11.1, 11.2, 11.3
"""
import datetime as dt
from typing import Optional, List

from pydantic import BaseModel, Field


# ============ Dashboard Statistics ============

class DashboardStats(BaseModel):
    """Dashboard statistics response schema.
    
    Implements Requirement 11.1:
    - Display DAU, MAU, new users, and retention rate
    """
    stats_date: dt.date = Field(..., description="Statistics date", alias="date")
    
    # Daily Active Users
    dau: int = Field(..., description="Daily Active Users count")
    dau_change: float = Field(..., description="DAU change percentage vs yesterday")
    
    # Monthly Active Users
    mau: int = Field(..., description="Monthly Active Users count")
    mau_change: float = Field(..., description="MAU change percentage vs previous month")
    
    # New Users
    new_users_today: int = Field(..., description="New users registered today")
    new_users_change: float = Field(..., description="New users change vs yesterday")
    new_users_month: int = Field(..., description="New users registered this month")
    new_users_month_change: float = Field(..., description="New users change vs previous month")
    
    # Totals
    total_users: int = Field(..., description="Total registered users")
    total_records: int = Field(..., description="Total ledger records")
    
    # Retention
    retention_rate_7d: float = Field(..., description="7-day retention rate percentage")


    model_config = {"populate_by_name": True}


class DashboardStatsRequest(BaseModel):
    """Request schema for dashboard statistics."""
    target_date: Optional[dt.date] = Field(None, description="Target date (defaults to today)")


# ============ Feature Usage Statistics ============

class FeatureUsageItem(BaseModel):
    """Single feature usage statistics."""
    feature_name: str = Field(..., description="Feature display name")
    feature_code: str = Field(..., description="Feature code/identifier")
    usage_count: int = Field(..., description="Total usage count")
    unique_users: int = Field(..., description="Unique users who used this feature")
    percentage: float = Field(default=0.0, description="Percentage of total usage")


class FeatureUsageStats(BaseModel):
    """Feature usage statistics response schema.
    
    Implements Requirement 11.2:
    - Show usage statistics for each core feature
    """
    start_date: dt.date = Field(..., description="Statistics start date")
    end_date: dt.date = Field(..., description="Statistics end date")
    items: List[FeatureUsageItem] = Field(default_factory=list, description="Feature usage items")
    total_usage: int = Field(..., description="Total usage across all features")


class FeatureUsageRequest(BaseModel):
    """Request schema for feature usage statistics."""
    start_date: Optional[dt.date] = Field(None, description="Start date (defaults to 30 days ago)")
    end_date: Optional[dt.date] = Field(None, description="End date (defaults to today)")


# ============ User Growth Trend ============

class UserGrowthItem(BaseModel):
    """Single day user growth data."""
    item_date: dt.date = Field(..., description="Date", alias="date")
    new_users: int = Field(..., description="New users on this date")
    
    model_config = {"populate_by_name": True}


class UserGrowthTrend(BaseModel):
    """User growth trend response schema."""
    start_date: dt.date = Field(..., description="Trend start date")
    end_date: dt.date = Field(..., description="Trend end date")
    items: List[UserGrowthItem] = Field(default_factory=list, description="Daily growth items")
    total_new_users: int = Field(..., description="Total new users in period")


class UserGrowthRequest(BaseModel):
    """Request schema for user growth trend."""
    start_date: Optional[dt.date] = Field(None, description="Start date (defaults to 30 days ago)")
    end_date: Optional[dt.date] = Field(None, description="End date (defaults to today)")


# ============ Retention Statistics ============

class RetentionCohort(BaseModel):
    """Single retention cohort data."""
    period: int = Field(..., description="Retention period (days after registration)")
    cohort_date: dt.date = Field(..., description="Date of this period", alias="date")
    retained_users: int = Field(..., description="Number of retained users")
    retention_rate: float = Field(..., description="Retention rate percentage")
    
    model_config = {"populate_by_name": True}


class RetentionStats(BaseModel):
    """Retention statistics response schema."""
    cohort_date: dt.date = Field(..., description="Cohort registration date")
    cohort_size: int = Field(..., description="Number of users in cohort")
    cohorts: List[RetentionCohort] = Field(default_factory=list, description="Retention by period")


class RetentionRequest(BaseModel):
    """Request schema for retention statistics."""
    cohort_date: Optional[dt.date] = Field(None, description="Cohort date (defaults to 7 days ago)")
    periods: int = Field(default=7, ge=1, le=30, description="Number of retention periods")


# ============ Report Export ============

class ReportExportRequest(BaseModel):
    """Request schema for report export.
    
    Implements Requirement 11.3:
    - Generate downloadable Excel/PDF reports
    """
    report_type: str = Field(..., description="Report type: dashboard, feature_usage, user_growth, retention")
    export_format: str = Field(default="excel", description="Export format: excel or pdf", alias="format")
    start_date: Optional[dt.date] = Field(None, description="Report start date")
    end_date: Optional[dt.date] = Field(None, description="Report end date")
    
    model_config = {"populate_by_name": True}


class ReportExportResponse(BaseModel):
    """Response schema for report export."""
    download_url: str = Field(..., description="Download URL for the report")
    filename: str = Field(..., description="Report filename")
    expires_at: dt.datetime = Field(..., description="URL expiration time")
