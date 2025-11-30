"""Statistics API routes.

Implements statistics endpoints for gift money data analysis.
"""
from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Query

from app.core.deps import CurrentUser, DbSession
from app.schemas.stats import (
    StatsSummary,
    MonthlyTrend,
    MonthlyTrendResponse,
    EventDistribution,
    EventDistributionResponse,
    TopContact,
    TopContactsResponse,
    ContactBalance,
)
from app.services.stats_service import StatsService


router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/summary", response_model=StatsSummary)
async def get_summary(
    current_user: CurrentUser,
    db: DbSession,
    start_date: Optional[date] = Query(default=None, description="Start date filter"),
    end_date: Optional[date] = Query(default=None, description="End date filter"),
) -> StatsSummary:
    """Get summary statistics for the authenticated user.
    
    Returns total income, total expense, net balance, and record count
    for the specified period.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        start_date: Optional start date filter (inclusive)
        end_date: Optional end date filter (inclusive)
        
    Returns:
        StatsSummary with aggregated statistics
    """
    service = StatsService(db)
    result = await service.get_summary(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )
    
    return StatsSummary(**result)



@router.get("/monthly-trend", response_model=MonthlyTrendResponse)
async def get_monthly_trend(
    current_user: CurrentUser,
    db: DbSession,
    year: Optional[int] = Query(default=None, description="Year filter"),
    months: int = Query(default=12, ge=1, le=24, description="Number of months to return"),
) -> MonthlyTrendResponse:
    """Get monthly income and expense trends.
    
    Returns income and expense aggregated by month, ordered chronologically.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        year: Optional year filter
        months: Number of months to return (default 12)
        
    Returns:
        MonthlyTrendResponse with monthly data points
    """
    service = StatsService(db)
    result = await service.get_monthly_trend(
        user_id=current_user.id,
        year=year,
        months=months,
    )
    
    trends = [MonthlyTrend(**item) for item in result]
    return MonthlyTrendResponse(trends=trends)


@router.get("/event-distribution", response_model=EventDistributionResponse)
async def get_event_distribution(
    current_user: CurrentUser,
    db: DbSession,
    direction: Optional[int] = Query(default=None, ge=-1, le=1, description="Direction filter (1=income, -1=expense)"),
    start_date: Optional[date] = Query(default=None, description="Start date filter"),
    end_date: Optional[date] = Query(default=None, description="End date filter"),
) -> EventDistributionResponse:
    """Get expense/income distribution by event type.
    
    Returns amount and percentage breakdown by event type.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        direction: Optional direction filter (1=income, -1=expense)
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        EventDistributionResponse with distribution data
    """
    service = StatsService(db)
    result = await service.get_event_distribution(
        user_id=current_user.id,
        direction=direction,
        start_date=start_date,
        end_date=end_date,
    )
    
    distribution = [EventDistribution(**item) for item in result]
    return EventDistributionResponse(distribution=distribution)


@router.get("/top-contacts", response_model=TopContactsResponse)
async def get_top_contacts(
    current_user: CurrentUser,
    db: DbSession,
    limit: int = Query(default=10, ge=1, le=50, description="Maximum number of contacts"),
    direction: Optional[int] = Query(default=None, ge=-1, le=1, description="Direction filter (1=income, -1=expense)"),
    start_date: Optional[date] = Query(default=None, description="Start date filter"),
    end_date: Optional[date] = Query(default=None, description="End date filter"),
) -> TopContactsResponse:
    """Get top contacts by total transaction amount.
    
    Returns contacts ranked by total transaction amount in descending order.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        limit: Maximum number of contacts to return (default 10)
        direction: Optional direction filter (1=income, -1=expense)
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        TopContactsResponse with ranked contacts
    """
    service = StatsService(db)
    result = await service.get_top_contacts(
        user_id=current_user.id,
        limit=limit,
        direction=direction,
        start_date=start_date,
        end_date=end_date,
    )
    
    contacts = [TopContact(**item) for item in result]
    return TopContactsResponse(contacts=contacts)


@router.get("/contacts/{contact_id}/balance", response_model=ContactBalance)
async def get_contact_balance(
    contact_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> ContactBalance:
    """Get balance statistics for a specific contact.
    
    Returns total income, total expense, and net balance for all
    transactions with the specified contact.
    
    Args:
        contact_id: Contact ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ContactBalance with contact statistics
        
    Raises:
        HTTPException: 404 if contact not found
    """
    service = StatsService(db)
    result = await service.get_contact_balance(
        user_id=current_user.id,
        contact_id=contact_id,
    )
    
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with ID {contact_id} not found",
        )
    
    return ContactBalance(**result)
