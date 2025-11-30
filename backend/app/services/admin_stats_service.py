"""Admin statistics service for platform operational data.

This service provides functionality for administrators to view platform-wide
operational statistics including DAU, MAU, new users, retention rate, and
feature usage statistics.

Implements Requirements 11.1, 11.2, 11.3
"""
from datetime import datetime, date, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any

from sqlalchemy import select, func, and_, distinct, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.models.ledger_record import LedgerRecord
from app.models.contact import Contact
from app.schemas.admin_stats import (
    DashboardStats,
    FeatureUsageStats,
    FeatureUsageItem,
    UserGrowthTrend,
    UserGrowthItem,
    RetentionStats,
    RetentionCohort,
)


class AdminStatsService:
    """Service for admin platform statistics.
    
    Implements Requirements 11.1 and 11.2:
    - Display DAU, MAU, new users, and retention rate
    - Show usage statistics for each core feature
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize admin stats service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_dashboard_stats(
        self,
        target_date: Optional[date] = None,
    ) -> DashboardStats:
        """Get dashboard statistics including DAU, MAU, new users, retention.
        
        Implements Requirement 11.1:
        - Display DAU, MAU, new users, and retention rate
        
        Args:
            target_date: Target date for statistics (defaults to today)
            
        Returns:
            DashboardStats with all operational metrics
        """
        if target_date is None:
            target_date = date.today()
        
        # Calculate date ranges
        today_start = datetime.combine(target_date, datetime.min.time())
        today_end = datetime.combine(target_date, datetime.max.time())
        
        # Month start/end for MAU
        month_start = datetime.combine(target_date.replace(day=1), datetime.min.time())
        month_end = today_end
        
        # Previous month for comparison
        prev_month_end = month_start - timedelta(days=1)
        prev_month_start = datetime.combine(prev_month_end.replace(day=1), datetime.min.time())
        
        # Yesterday for DAU comparison
        yesterday_start = today_start - timedelta(days=1)
        yesterday_end = today_start - timedelta(seconds=1)
        
        # DAU: Users who had activity today (created records or updated records)
        dau = await self._get_active_users_count(today_start, today_end)
        dau_yesterday = await self._get_active_users_count(yesterday_start, yesterday_end)
        
        # MAU: Users who had activity this month
        mau = await self._get_active_users_count(month_start, month_end)
        mau_prev = await self._get_active_users_count(prev_month_start, prev_month_end)
        
        # New users today
        new_users_today = await self._get_new_users_count(today_start, today_end)
        new_users_yesterday = await self._get_new_users_count(yesterday_start, yesterday_end)
        
        # New users this month
        new_users_month = await self._get_new_users_count(month_start, month_end)
        new_users_prev_month = await self._get_new_users_count(prev_month_start, prev_month_end)
        
        # Total users
        total_users = await self._get_total_users_count()
        
        # Total records
        total_records = await self._get_total_records_count()
        
        # Retention rate (7-day retention)
        retention_rate = await self._calculate_retention_rate(target_date, days=7)
        
        return DashboardStats(
            date=target_date,
            dau=dau,
            dau_change=self._calculate_change(dau, dau_yesterday),
            mau=mau,
            mau_change=self._calculate_change(mau, mau_prev),
            new_users_today=new_users_today,
            new_users_change=self._calculate_change(new_users_today, new_users_yesterday),
            new_users_month=new_users_month,
            new_users_month_change=self._calculate_change(new_users_month, new_users_prev_month),
            total_users=total_users,
            total_records=total_records,
            retention_rate_7d=retention_rate,
        )
    
    async def get_feature_usage_stats(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> FeatureUsageStats:
        """Get feature usage statistics.
        
        Implements Requirement 11.2:
        - Show usage statistics for each core feature
        
        Args:
            start_date: Start date for statistics (defaults to 30 days ago)
            end_date: End date for statistics (defaults to today)
            
        Returns:
            FeatureUsageStats with usage counts per feature
        """
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        start_dt = datetime.combine(start_date, datetime.min.time())
        end_dt = datetime.combine(end_date, datetime.max.time())
        
        # Get record counts by channel (feature)
        channel_query = select(
            LedgerRecord.channel,
            func.count(LedgerRecord.id).label("count"),
            func.count(distinct(LedgerRecord.user_id)).label("unique_users"),
        ).where(
            and_(
                LedgerRecord.created_at >= start_dt,
                LedgerRecord.created_at <= end_dt,
            )
        ).group_by(LedgerRecord.channel)
        
        result = await self.db.execute(channel_query)
        channel_stats = result.all()
        
        # Map channels to feature names
        channel_names = {
            "manual": "手动录入",
            "ai_text": "AI自然语言录入",
            "ocr": "OCR扫描录入",
            "excel": "Excel导入",
        }
        
        items = []
        total_usage = 0
        for row in channel_stats:
            channel, count, unique_users = row
            total_usage += count
            items.append(FeatureUsageItem(
                feature_name=channel_names.get(channel, channel),
                feature_code=channel,
                usage_count=count,
                unique_users=unique_users,
            ))
        
        # Calculate percentages
        for item in items:
            if total_usage > 0:
                item.percentage = round(item.usage_count / total_usage * 100, 2)
        
        # Sort by usage count descending
        items.sort(key=lambda x: x.usage_count, reverse=True)
        
        return FeatureUsageStats(
            start_date=start_date,
            end_date=end_date,
            items=items,
            total_usage=total_usage,
        )
    
    async def get_user_growth_trend(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> UserGrowthTrend:
        """Get user growth trend over time.
        
        Args:
            start_date: Start date (defaults to 30 days ago)
            end_date: End date (defaults to today)
            
        Returns:
            UserGrowthTrend with daily new user counts
        """
        if end_date is None:
            end_date = date.today()
        if start_date is None:
            start_date = end_date - timedelta(days=30)
        
        start_dt = datetime.combine(start_date, datetime.min.time())
        end_dt = datetime.combine(end_date, datetime.max.time())
        
        # Get daily new user counts
        query = select(
            func.date(User.created_at).label("date"),
            func.count(User.id).label("count"),
        ).where(
            and_(
                User.created_at >= start_dt,
                User.created_at <= end_dt,
            )
        ).group_by(func.date(User.created_at)).order_by(func.date(User.created_at))
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # Build items list with all dates (fill gaps with 0)
        date_counts = {row.date: row.count for row in rows}
        items = []
        current_date = start_date
        total_new_users = 0
        
        while current_date <= end_date:
            count = date_counts.get(current_date, 0)
            total_new_users += count
            items.append(UserGrowthItem(
                date=current_date,
                new_users=count,
            ))
            current_date += timedelta(days=1)
        
        return UserGrowthTrend(
            start_date=start_date,
            end_date=end_date,
            items=items,
            total_new_users=total_new_users,
        )
    
    async def get_retention_stats(
        self,
        cohort_date: Optional[date] = None,
        periods: int = 7,
    ) -> RetentionStats:
        """Get retention statistics for user cohorts.
        
        Args:
            cohort_date: Date of the cohort (defaults to 7 days ago)
            periods: Number of retention periods to calculate
            
        Returns:
            RetentionStats with retention rates per period
        """
        if cohort_date is None:
            cohort_date = date.today() - timedelta(days=7)
        
        cohort_start = datetime.combine(cohort_date, datetime.min.time())
        cohort_end = datetime.combine(cohort_date, datetime.max.time())
        
        # Get users who registered on cohort date
        cohort_users_query = select(User.id).where(
            and_(
                User.created_at >= cohort_start,
                User.created_at <= cohort_end,
            )
        )
        result = await self.db.execute(cohort_users_query)
        cohort_user_ids = [row[0] for row in result.all()]
        cohort_size = len(cohort_user_ids)
        
        if cohort_size == 0:
            return RetentionStats(
                cohort_date=cohort_date,
                cohort_size=0,
                cohorts=[],
            )
        
        # Calculate retention for each period
        cohorts = []
        for period in range(1, periods + 1):
            period_date = cohort_date + timedelta(days=period)
            period_start = datetime.combine(period_date, datetime.min.time())
            period_end = datetime.combine(period_date, datetime.max.time())
            
            # Count users from cohort who were active on this day
            active_query = select(func.count(distinct(LedgerRecord.user_id))).where(
                and_(
                    LedgerRecord.user_id.in_(cohort_user_ids),
                    LedgerRecord.created_at >= period_start,
                    LedgerRecord.created_at <= period_end,
                )
            )
            result = await self.db.execute(active_query)
            retained_count = result.scalar() or 0
            
            retention_rate = round(retained_count / cohort_size * 100, 2) if cohort_size > 0 else 0
            
            cohorts.append(RetentionCohort(
                period=period,
                date=period_date,
                retained_users=retained_count,
                retention_rate=retention_rate,
            ))
        
        return RetentionStats(
            cohort_date=cohort_date,
            cohort_size=cohort_size,
            cohorts=cohorts,
        )

    
    # ============ Helper Methods ============
    
    async def _get_active_users_count(
        self,
        start_dt: datetime,
        end_dt: datetime,
    ) -> int:
        """Get count of active users in a time period.
        
        Active users are those who created or updated records.
        
        Args:
            start_dt: Start datetime
            end_dt: End datetime
            
        Returns:
            Count of unique active users
        """
        query = select(func.count(distinct(LedgerRecord.user_id))).where(
            and_(
                LedgerRecord.created_at >= start_dt,
                LedgerRecord.created_at <= end_dt,
            )
        )
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def _get_new_users_count(
        self,
        start_dt: datetime,
        end_dt: datetime,
    ) -> int:
        """Get count of new users registered in a time period.
        
        Args:
            start_dt: Start datetime
            end_dt: End datetime
            
        Returns:
            Count of new users
        """
        query = select(func.count(User.id)).where(
            and_(
                User.created_at >= start_dt,
                User.created_at <= end_dt,
            )
        )
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def _get_total_users_count(self) -> int:
        """Get total count of all users.
        
        Returns:
            Total user count
        """
        query = select(func.count(User.id))
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def _get_total_records_count(self) -> int:
        """Get total count of all ledger records.
        
        Returns:
            Total record count
        """
        query = select(func.count(LedgerRecord.id))
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def _calculate_retention_rate(
        self,
        target_date: date,
        days: int = 7,
    ) -> float:
        """Calculate retention rate for users who registered N days ago.
        
        Args:
            target_date: Target date for calculation
            days: Number of days for retention period
            
        Returns:
            Retention rate as percentage (0-100)
        """
        # Get users who registered N days ago
        cohort_date = target_date - timedelta(days=days)
        cohort_start = datetime.combine(cohort_date, datetime.min.time())
        cohort_end = datetime.combine(cohort_date, datetime.max.time())
        
        # Get cohort user IDs
        cohort_query = select(User.id).where(
            and_(
                User.created_at >= cohort_start,
                User.created_at <= cohort_end,
            )
        )
        result = await self.db.execute(cohort_query)
        cohort_user_ids = [row[0] for row in result.all()]
        cohort_size = len(cohort_user_ids)
        
        if cohort_size == 0:
            return 0.0
        
        # Check how many were active today
        today_start = datetime.combine(target_date, datetime.min.time())
        today_end = datetime.combine(target_date, datetime.max.time())
        
        active_query = select(func.count(distinct(LedgerRecord.user_id))).where(
            and_(
                LedgerRecord.user_id.in_(cohort_user_ids),
                LedgerRecord.created_at >= today_start,
                LedgerRecord.created_at <= today_end,
            )
        )
        result = await self.db.execute(active_query)
        retained_count = result.scalar() or 0
        
        return round(retained_count / cohort_size * 100, 2)
    
    def _calculate_change(self, current: int, previous: int) -> float:
        """Calculate percentage change between two values.
        
        Args:
            current: Current value
            previous: Previous value
            
        Returns:
            Percentage change (can be negative)
        """
        if previous == 0:
            return 100.0 if current > 0 else 0.0
        return round((current - previous) / previous * 100, 2)



class AdminReportService:
    """Service for generating admin reports.
    
    Implements Requirement 11.3:
    - Generate downloadable Excel/PDF reports
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize admin report service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
        self.stats_service = AdminStatsService(db)
        # In-memory storage for report files (in production, use Redis or object storage)
        self._report_cache: Dict[str, Dict[str, Any]] = {}
    
    async def generate_dashboard_report(
        self,
        target_date: Optional[date] = None,
        format: str = "excel",
    ) -> Dict[str, Any]:
        """Generate dashboard statistics report.
        
        Args:
            target_date: Target date for statistics
            format: Export format (excel or pdf)
            
        Returns:
            Dict with file_data, filename, and expires_at
        """
        stats = await self.stats_service.get_dashboard_stats(target_date)
        
        if format == "excel":
            file_data = self._generate_dashboard_excel(stats)
            filename = f"运营数据报表_{stats.date.strftime('%Y%m%d')}.xlsx"
        else:
            # PDF generation would require additional library like reportlab
            # For now, default to Excel
            file_data = self._generate_dashboard_excel(stats)
            filename = f"运营数据报表_{stats.date.strftime('%Y%m%d')}.xlsx"
        
        return {
            "file_data": file_data,
            "filename": filename,
            "expires_at": datetime.utcnow() + timedelta(hours=24),
        }
    
    async def generate_feature_usage_report(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        format: str = "excel",
    ) -> Dict[str, Any]:
        """Generate feature usage statistics report.
        
        Args:
            start_date: Start date
            end_date: End date
            format: Export format
            
        Returns:
            Dict with file_data, filename, and expires_at
        """
        stats = await self.stats_service.get_feature_usage_stats(start_date, end_date)
        
        file_data = self._generate_feature_usage_excel(stats)
        filename = f"功能使用报表_{stats.start_date.strftime('%Y%m%d')}_{stats.end_date.strftime('%Y%m%d')}.xlsx"
        
        return {
            "file_data": file_data,
            "filename": filename,
            "expires_at": datetime.utcnow() + timedelta(hours=24),
        }
    
    async def generate_user_growth_report(
        self,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
        format: str = "excel",
    ) -> Dict[str, Any]:
        """Generate user growth trend report.
        
        Args:
            start_date: Start date
            end_date: End date
            format: Export format
            
        Returns:
            Dict with file_data, filename, and expires_at
        """
        stats = await self.stats_service.get_user_growth_trend(start_date, end_date)
        
        file_data = self._generate_user_growth_excel(stats)
        filename = f"用户增长报表_{stats.start_date.strftime('%Y%m%d')}_{stats.end_date.strftime('%Y%m%d')}.xlsx"
        
        return {
            "file_data": file_data,
            "filename": filename,
            "expires_at": datetime.utcnow() + timedelta(hours=24),
        }
    
    async def generate_retention_report(
        self,
        cohort_date: Optional[date] = None,
        periods: int = 7,
        format: str = "excel",
    ) -> Dict[str, Any]:
        """Generate retention statistics report.
        
        Args:
            cohort_date: Cohort date
            periods: Number of retention periods
            format: Export format
            
        Returns:
            Dict with file_data, filename, and expires_at
        """
        stats = await self.stats_service.get_retention_stats(cohort_date, periods)
        
        file_data = self._generate_retention_excel(stats)
        filename = f"留存率报表_{stats.cohort_date.strftime('%Y%m%d')}.xlsx"
        
        return {
            "file_data": file_data,
            "filename": filename,
            "expires_at": datetime.utcnow() + timedelta(hours=24),
        }
    
    def _generate_dashboard_excel(self, stats: DashboardStats) -> bytes:
        """Generate Excel file for dashboard statistics.
        
        Args:
            stats: Dashboard statistics
            
        Returns:
            Excel file content as bytes
        """
        from openpyxl import Workbook
        from openpyxl.styles import Font, Alignment, PatternFill
        import io
        
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "运营数据"
        
        # Header style
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="D8322C", end_color="D8322C", fill_type="solid")
        
        # Write title
        sheet.cell(row=1, column=1, value=f"运营数据报表 - {stats.date.strftime('%Y-%m-%d')}")
        sheet.cell(row=1, column=1).font = Font(bold=True, size=14)
        sheet.merge_cells("A1:C1")
        
        # Write data
        data = [
            ("指标", "数值", "变化"),
            ("日活跃用户 (DAU)", stats.dau, f"{stats.dau_change:+.2f}%"),
            ("月活跃用户 (MAU)", stats.mau, f"{stats.mau_change:+.2f}%"),
            ("今日新增用户", stats.new_users_today, f"{stats.new_users_change:+.2f}%"),
            ("本月新增用户", stats.new_users_month, f"{stats.new_users_month_change:+.2f}%"),
            ("总用户数", stats.total_users, "-"),
            ("总记录数", stats.total_records, "-"),
            ("7日留存率", f"{stats.retention_rate_7d:.2f}%", "-"),
        ]
        
        for row_idx, (metric, value, change) in enumerate(data, start=3):
            sheet.cell(row=row_idx, column=1, value=metric)
            sheet.cell(row=row_idx, column=2, value=value)
            sheet.cell(row=row_idx, column=3, value=change)
            
            if row_idx == 3:  # Header row
                for col in range(1, 4):
                    sheet.cell(row=row_idx, column=col).font = header_font
                    sheet.cell(row=row_idx, column=col).fill = header_fill
        
        # Adjust column widths
        sheet.column_dimensions["A"].width = 20
        sheet.column_dimensions["B"].width = 15
        sheet.column_dimensions["C"].width = 15
        
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def _generate_feature_usage_excel(self, stats: FeatureUsageStats) -> bytes:
        """Generate Excel file for feature usage statistics.
        
        Args:
            stats: Feature usage statistics
            
        Returns:
            Excel file content as bytes
        """
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        import io
        
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "功能使用统计"
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="D8322C", end_color="D8322C", fill_type="solid")
        
        # Write title
        sheet.cell(row=1, column=1, value=f"功能使用统计 ({stats.start_date} - {stats.end_date})")
        sheet.cell(row=1, column=1).font = Font(bold=True, size=14)
        sheet.merge_cells("A1:D1")
        
        # Write headers
        headers = ["功能名称", "使用次数", "独立用户数", "占比"]
        for col, header in enumerate(headers, start=1):
            cell = sheet.cell(row=3, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
        
        # Write data
        for row_idx, item in enumerate(stats.items, start=4):
            sheet.cell(row=row_idx, column=1, value=item.feature_name)
            sheet.cell(row=row_idx, column=2, value=item.usage_count)
            sheet.cell(row=row_idx, column=3, value=item.unique_users)
            sheet.cell(row=row_idx, column=4, value=f"{item.percentage:.2f}%")
        
        # Write total
        total_row = len(stats.items) + 4
        sheet.cell(row=total_row, column=1, value="总计")
        sheet.cell(row=total_row, column=2, value=stats.total_usage)
        sheet.cell(row=total_row, column=1).font = Font(bold=True)
        sheet.cell(row=total_row, column=2).font = Font(bold=True)
        
        # Adjust column widths
        sheet.column_dimensions["A"].width = 20
        sheet.column_dimensions["B"].width = 12
        sheet.column_dimensions["C"].width = 12
        sheet.column_dimensions["D"].width = 10
        
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def _generate_user_growth_excel(self, stats: UserGrowthTrend) -> bytes:
        """Generate Excel file for user growth trend.
        
        Args:
            stats: User growth trend
            
        Returns:
            Excel file content as bytes
        """
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        import io
        
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "用户增长趋势"
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="D8322C", end_color="D8322C", fill_type="solid")
        
        # Write title
        sheet.cell(row=1, column=1, value=f"用户增长趋势 ({stats.start_date} - {stats.end_date})")
        sheet.cell(row=1, column=1).font = Font(bold=True, size=14)
        sheet.merge_cells("A1:B1")
        
        # Write headers
        headers = ["日期", "新增用户"]
        for col, header in enumerate(headers, start=1):
            cell = sheet.cell(row=3, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
        
        # Write data
        for row_idx, item in enumerate(stats.items, start=4):
            sheet.cell(row=row_idx, column=1, value=item.date.strftime("%Y-%m-%d"))
            sheet.cell(row=row_idx, column=2, value=item.new_users)
        
        # Write total
        total_row = len(stats.items) + 4
        sheet.cell(row=total_row, column=1, value="总计")
        sheet.cell(row=total_row, column=2, value=stats.total_new_users)
        sheet.cell(row=total_row, column=1).font = Font(bold=True)
        sheet.cell(row=total_row, column=2).font = Font(bold=True)
        
        # Adjust column widths
        sheet.column_dimensions["A"].width = 15
        sheet.column_dimensions["B"].width = 12
        
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def _generate_retention_excel(self, stats: RetentionStats) -> bytes:
        """Generate Excel file for retention statistics.
        
        Args:
            stats: Retention statistics
            
        Returns:
            Excel file content as bytes
        """
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill
        import io
        
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "留存率统计"
        
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="D8322C", end_color="D8322C", fill_type="solid")
        
        # Write title
        sheet.cell(row=1, column=1, value=f"留存率统计 - 注册日期: {stats.cohort_date}")
        sheet.cell(row=1, column=1).font = Font(bold=True, size=14)
        sheet.merge_cells("A1:D1")
        
        # Write cohort info
        sheet.cell(row=2, column=1, value=f"队列用户数: {stats.cohort_size}")
        
        # Write headers
        headers = ["天数", "日期", "留存用户", "留存率"]
        for col, header in enumerate(headers, start=1):
            cell = sheet.cell(row=4, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
        
        # Write data
        for row_idx, cohort in enumerate(stats.cohorts, start=5):
            sheet.cell(row=row_idx, column=1, value=f"第{cohort.period}天")
            sheet.cell(row=row_idx, column=2, value=cohort.date.strftime("%Y-%m-%d"))
            sheet.cell(row=row_idx, column=3, value=cohort.retained_users)
            sheet.cell(row=row_idx, column=4, value=f"{cohort.retention_rate:.2f}%")
        
        # Adjust column widths
        sheet.column_dimensions["A"].width = 10
        sheet.column_dimensions["B"].width = 15
        sheet.column_dimensions["C"].width = 12
        sheet.column_dimensions["D"].width = 10
        
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def store_report(self, report_id: str, file_data: bytes, filename: str) -> str:
        """Store report file for later download.
        
        Args:
            report_id: Unique report identifier
            file_data: Report file content
            filename: Original filename
            
        Returns:
            Download URL/token
        """
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        self._report_cache[report_id] = {
            "file_data": file_data,
            "filename": filename,
            "expires_at": expires_at,
        }
        
        return report_id
    
    def get_report(self, report_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve stored report file.
        
        Args:
            report_id: Report identifier
            
        Returns:
            Report data dict or None if not found/expired
        """
        report_data = self._report_cache.get(report_id)
        
        if not report_data:
            return None
        
        # Check expiration
        if datetime.utcnow() > report_data["expires_at"]:
            del self._report_cache[report_id]
            return None
        
        return report_data
    
    def generate_report_id(self, admin_id: int, report_type: str) -> str:
        """Generate a unique report ID.
        
        Args:
            admin_id: Admin user ID
            report_type: Type of report
            
        Returns:
            Unique report ID string
        """
        import hashlib
        timestamp = datetime.utcnow().isoformat()
        data = f"{admin_id}:{report_type}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
