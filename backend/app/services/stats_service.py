"""Statistics service for gift money data analysis.

This service implements statistics calculations for:
- Total income, expense, and net balance
- Monthly trends
- Event type distribution
- Top contacts by transaction amount
- Contact balance calculation
"""
from datetime import date
from decimal import Decimal
from typing import Optional, List

from sqlalchemy import select, func, and_, desc, extract, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ledger_record import LedgerRecord
from app.models.contact import Contact


class StatsService:
    """Service for handling statistics operations.
    
    All operations enforce data isolation by filtering on user_id.
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize stats service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_summary(
        self,
        user_id: int,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> dict:
        """Get summary statistics for a user.
        
        Calculates total income, total expense, net balance, and record count
        for the specified period.
        
        Args:
            user_id: User ID (for data isolation)
            start_date: Optional start date filter (inclusive)
            end_date: Optional end date filter (inclusive)
            
        Returns:
            Dict with total_income, total_expense, net_balance, record_count
        """
        # Build base filter conditions
        conditions = [LedgerRecord.user_id == user_id]
        if start_date is not None:
            conditions.append(LedgerRecord.event_date >= start_date)
        if end_date is not None:
            conditions.append(LedgerRecord.event_date <= end_date)
        
        # Query for income (direction = 1)
        income_result = await self.db.execute(
            select(func.coalesce(func.sum(LedgerRecord.amount), 0)).where(
                and_(*conditions, LedgerRecord.direction == 1)
            )
        )
        total_income = Decimal(str(income_result.scalar() or 0))
        
        # Query for expense (direction = -1)
        expense_result = await self.db.execute(
            select(func.coalesce(func.sum(LedgerRecord.amount), 0)).where(
                and_(*conditions, LedgerRecord.direction == -1)
            )
        )
        total_expense = Decimal(str(expense_result.scalar() or 0))
        
        # Query for record count
        count_result = await self.db.execute(
            select(func.count(LedgerRecord.id)).where(and_(*conditions))
        )
        record_count = count_result.scalar() or 0
        
        # Determine period description
        if start_date and end_date:
            period = f"{start_date.isoformat()} to {end_date.isoformat()}"
        elif start_date:
            period = f"from {start_date.isoformat()}"
        elif end_date:
            period = f"until {end_date.isoformat()}"
        else:
            period = "all"
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "record_count": record_count,
            "period": period,
        }
    
    async def get_monthly_trend(
        self,
        user_id: int,
        year: Optional[int] = None,
        months: int = 12,
    ) -> List[dict]:
        """Get monthly income and expense trends.
        
        Args:
            user_id: User ID (for data isolation)
            year: Optional year filter (if None, returns last N months)
            months: Number of months to return (default 12)
            
        Returns:
            List of dicts with month, income, expense for each month
        """
        # Build base conditions
        conditions = [LedgerRecord.user_id == user_id]
        
        if year is not None:
            conditions.append(extract('year', LedgerRecord.event_date) == year)
        
        # Query for monthly aggregation
        # Group by year and month, sum income and expense separately
        query = (
            select(
                extract('year', LedgerRecord.event_date).label('year'),
                extract('month', LedgerRecord.event_date).label('month'),
                func.sum(
                    case(
                        (LedgerRecord.direction == 1, LedgerRecord.amount),
                        else_=Decimal('0')
                    )
                ).label('income'),
                func.sum(
                    case(
                        (LedgerRecord.direction == -1, LedgerRecord.amount),
                        else_=Decimal('0')
                    )
                ).label('expense'),
            )
            .where(and_(*conditions))
            .group_by(
                extract('year', LedgerRecord.event_date),
                extract('month', LedgerRecord.event_date)
            )
            .order_by(
                desc(extract('year', LedgerRecord.event_date)),
                desc(extract('month', LedgerRecord.event_date))
            )
            .limit(months)
        )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # Convert to list of dicts, ordered chronologically
        trends = []
        for row in reversed(rows):
            year_val = int(row.year) if row.year else 0
            month_val = int(row.month) if row.month else 0
            trends.append({
                "month": f"{year_val}-{month_val:02d}",
                "income": Decimal(str(row.income or 0)),
                "expense": Decimal(str(row.expense or 0)),
            })
        
        return trends

    
    async def get_event_distribution(
        self,
        user_id: int,
        direction: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[dict]:
        """Get expense/income distribution by event type.
        
        Args:
            user_id: User ID (for data isolation)
            direction: Optional direction filter (1=income, -1=expense)
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of dicts with event_type, amount, percentage
        """
        # Build conditions
        conditions = [LedgerRecord.user_id == user_id]
        if direction is not None:
            conditions.append(LedgerRecord.direction == direction)
        if start_date is not None:
            conditions.append(LedgerRecord.event_date >= start_date)
        if end_date is not None:
            conditions.append(LedgerRecord.event_date <= end_date)
        
        # Query for event type aggregation
        query = (
            select(
                LedgerRecord.event_type,
                func.sum(LedgerRecord.amount).label('amount'),
            )
            .where(and_(*conditions))
            .group_by(LedgerRecord.event_type)
            .order_by(desc(func.sum(LedgerRecord.amount)))
        )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # Calculate total for percentage
        total = sum(Decimal(str(row.amount or 0)) for row in rows)
        
        # Convert to list of dicts with percentage
        distribution = []
        for row in rows:
            amount = Decimal(str(row.amount or 0))
            percentage = float(amount / total * 100) if total > 0 else 0.0
            distribution.append({
                "event_type": row.event_type,
                "amount": amount,
                "percentage": round(percentage, 2),
            })
        
        return distribution
    
    async def get_top_contacts(
        self,
        user_id: int,
        limit: int = 10,
        direction: Optional[int] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> List[dict]:
        """Get top contacts by total transaction amount.
        
        Args:
            user_id: User ID (for data isolation)
            limit: Maximum number of contacts to return (default 10)
            direction: Optional direction filter (1=income, -1=expense)
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            List of dicts with contact_id, contact_name, total_amount, record_count
            ordered by total_amount descending
        """
        # Build conditions
        conditions = [
            LedgerRecord.user_id == user_id,
            LedgerRecord.contact_id.isnot(None),
        ]
        if direction is not None:
            conditions.append(LedgerRecord.direction == direction)
        if start_date is not None:
            conditions.append(LedgerRecord.event_date >= start_date)
        if end_date is not None:
            conditions.append(LedgerRecord.event_date <= end_date)
        
        # Query for contact aggregation with join
        query = (
            select(
                LedgerRecord.contact_id,
                Contact.name.label('contact_name'),
                func.sum(LedgerRecord.amount).label('total_amount'),
                func.count(LedgerRecord.id).label('record_count'),
            )
            .join(Contact, LedgerRecord.contact_id == Contact.id)
            .where(and_(*conditions))
            .group_by(LedgerRecord.contact_id, Contact.name)
            .order_by(desc(func.sum(LedgerRecord.amount)))
            .limit(limit)
        )
        
        result = await self.db.execute(query)
        rows = result.all()
        
        # Convert to list of dicts
        top_contacts = []
        for row in rows:
            top_contacts.append({
                "contact_id": row.contact_id,
                "contact_name": row.contact_name,
                "total_amount": Decimal(str(row.total_amount or 0)),
                "record_count": row.record_count or 0,
            })
        
        return top_contacts

    
    async def get_contact_balance(
        self,
        user_id: int,
        contact_id: int,
    ) -> Optional[dict]:
        """Get balance statistics for a specific contact.
        
        Calculates total income, total expense, and net balance for
        all transactions with a specific contact.
        
        Args:
            user_id: User ID (for data isolation)
            contact_id: Contact ID
            
        Returns:
            Dict with contact_id, contact_name, total_income, total_expense,
            net_balance, record_count, or None if contact not found
        """
        # Verify contact exists and belongs to user
        contact_result = await self.db.execute(
            select(Contact).where(
                and_(Contact.id == contact_id, Contact.user_id == user_id)
            )
        )
        contact = contact_result.scalar_one_or_none()
        if not contact:
            return None
        
        # Query for income (direction = 1)
        income_result = await self.db.execute(
            select(func.coalesce(func.sum(LedgerRecord.amount), 0)).where(
                and_(
                    LedgerRecord.contact_id == contact_id,
                    LedgerRecord.user_id == user_id,
                    LedgerRecord.direction == 1,
                )
            )
        )
        total_income = Decimal(str(income_result.scalar() or 0))
        
        # Query for expense (direction = -1)
        expense_result = await self.db.execute(
            select(func.coalesce(func.sum(LedgerRecord.amount), 0)).where(
                and_(
                    LedgerRecord.contact_id == contact_id,
                    LedgerRecord.user_id == user_id,
                    LedgerRecord.direction == -1,
                )
            )
        )
        total_expense = Decimal(str(expense_result.scalar() or 0))
        
        # Query for record count
        count_result = await self.db.execute(
            select(func.count(LedgerRecord.id)).where(
                and_(
                    LedgerRecord.contact_id == contact_id,
                    LedgerRecord.user_id == user_id,
                )
            )
        )
        record_count = count_result.scalar() or 0
        
        return {
            "contact_id": contact_id,
            "contact_name": contact.name,
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "record_count": record_count,
        }
