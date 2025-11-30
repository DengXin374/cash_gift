"""Admin statistics API endpoints.

This module provides API endpoints for admin platform statistics.

Implements Requirements 11.1, 11.2, 11.3
"""
from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.deps import (
    CurrentAdmin,
    require_permissions,
    require_any_permission,
)
from app.models.admin import AdminUser
from app.schemas.admin import Permission
from app.schemas.admin_stats import (
    DashboardStats,
    DashboardStatsRequest,
    FeatureUsageStats,
    FeatureUsageRequest,
    UserGrowthTrend,
    UserGrowthRequest,
    RetentionStats,
    RetentionRequest,
    ReportExportRequest,
    ReportExportResponse,
)
from app.services.admin_stats_service import AdminStatsService, AdminReportService


router = APIRouter(prefix="/stats", tags=["Admin Statistics"])


@router.get(
    "/dashboard",
    response_model=DashboardStats,
    summary="Get dashboard statistics",
    description="Get platform operational statistics including DAU, MAU, new users, and retention rate.",
)
async def get_dashboard_stats(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    target_date: Optional[date] = None,
) -> DashboardStats:
    """Get dashboard statistics.
    
    Implements Requirement 11.1:
    - Display DAU, MAU, new users, and retention rate
    
    Args:
        admin: Current authenticated admin user
        db: Database session
        target_date: Target date for statistics (defaults to today)
        
    Returns:
        DashboardStats with all operational metrics
    """
    service = AdminStatsService(db)
    return await service.get_dashboard_stats(target_date)


@router.get(
    "/feature-usage",
    response_model=FeatureUsageStats,
    summary="Get feature usage statistics",
    description="Get usage statistics for each core feature.",
)
async def get_feature_usage_stats(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> FeatureUsageStats:
    """Get feature usage statistics.
    
    Implements Requirement 11.2:
    - Show usage statistics for each core feature
    
    Args:
        admin: Current authenticated admin user
        db: Database session
        start_date: Start date (defaults to 30 days ago)
        end_date: End date (defaults to today)
        
    Returns:
        FeatureUsageStats with usage counts per feature
    """
    service = AdminStatsService(db)
    return await service.get_feature_usage_stats(start_date, end_date)


@router.get(
    "/user-growth",
    response_model=UserGrowthTrend,
    summary="Get user growth trend",
    description="Get daily new user registration trend.",
)
async def get_user_growth_trend(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> UserGrowthTrend:
    """Get user growth trend.
    
    Args:
        admin: Current authenticated admin user
        db: Database session
        start_date: Start date (defaults to 30 days ago)
        end_date: End date (defaults to today)
        
    Returns:
        UserGrowthTrend with daily new user counts
    """
    service = AdminStatsService(db)
    return await service.get_user_growth_trend(start_date, end_date)


@router.get(
    "/retention",
    response_model=RetentionStats,
    summary="Get retention statistics",
    description="Get user retention statistics for a cohort.",
)
async def get_retention_stats(
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_VIEW))],
    db: Annotated[AsyncSession, Depends(get_db)],
    cohort_date: Optional[date] = None,
    periods: int = 7,
) -> RetentionStats:
    """Get retention statistics.
    
    Args:
        admin: Current authenticated admin user
        db: Database session
        cohort_date: Cohort registration date (defaults to 7 days ago)
        periods: Number of retention periods (1-30)
        
    Returns:
        RetentionStats with retention rates per period
    """
    if periods < 1 or periods > 30:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Periods must be between 1 and 30",
        )
    
    service = AdminStatsService(db)
    return await service.get_retention_stats(cohort_date, periods)


@router.post(
    "/export",
    response_model=ReportExportResponse,
    summary="Export statistics report",
    description="Generate and export statistics report as Excel or PDF.",
)
async def export_report(
    request: ReportExportRequest,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_EXPORT))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ReportExportResponse:
    """Export statistics report.
    
    Implements Requirement 11.3:
    - Generate downloadable Excel/PDF reports
    
    Args:
        request: Export request with report type and format
        admin: Current authenticated admin user
        db: Database session
        
    Returns:
        ReportExportResponse with download URL
    """
    service = AdminReportService(db)
    
    # Generate report based on type
    if request.report_type == "dashboard":
        result = await service.generate_dashboard_report(
            target_date=request.start_date,
            format=request.export_format,
        )
    elif request.report_type == "feature_usage":
        result = await service.generate_feature_usage_report(
            start_date=request.start_date,
            end_date=request.end_date,
            format=request.export_format,
        )
    elif request.report_type == "user_growth":
        result = await service.generate_user_growth_report(
            start_date=request.start_date,
            end_date=request.end_date,
            format=request.export_format,
        )
    elif request.report_type == "retention":
        result = await service.generate_retention_report(
            cohort_date=request.start_date,
            format=request.export_format,
        )
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid report type: {request.report_type}. Valid types: dashboard, feature_usage, user_growth, retention",
        )
    
    # Store report and generate download URL
    report_id = service.generate_report_id(admin.id, request.report_type)
    service.store_report(report_id, result["file_data"], result["filename"])
    
    return ReportExportResponse(
        download_url=f"/api/admin/stats/download/{report_id}",
        filename=result["filename"],
        expires_at=result["expires_at"],
    )


@router.get(
    "/download/{report_id}",
    summary="Download exported report",
    description="Download a previously exported report.",
)
async def download_report(
    report_id: str,
    admin: Annotated[AdminUser, Depends(require_permissions(Permission.STATS_EXPORT))],
    db: Annotated[AsyncSession, Depends(get_db)],
) -> Response:
    """Download exported report.
    
    Args:
        report_id: Report identifier
        admin: Current authenticated admin user
        db: Database session
        
    Returns:
        File response with report content
    """
    service = AdminReportService(db)
    report_data = service.get_report(report_id)
    
    if not report_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Report not found or expired",
        )
    
    return Response(
        content=report_data["file_data"],
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f'attachment; filename="{report_data["filename"]}"',
        },
    )
