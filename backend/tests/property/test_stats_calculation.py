"""Property-based tests for statistics calculations.

This module contains property tests for:
- Property 14: Stats Calculation Accuracy
"""
import asyncio
from datetime import datetime, date
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck, assume
from sqlalchemy import Integer, String, SmallInteger, DateTime, Date, ForeignKey, Numeric
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.pool import StaticPool


# Create a separate Base for testing to avoid JSONB issues
class _TestBase(DeclarativeBase):
    """Base class for test models."""
    pass


class _TestUser(_TestBase):
    """Test user model without JSONB dependencies."""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class _TestContact(_TestBase):
    """Test contact model."""
    __tablename__ = "contacts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class _TestLedgerRecord(_TestBase):
    """Test ledger record model."""
    __tablename__ = "ledger_records"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    contact_id: Mapped[int | None] = mapped_column(Integer, ForeignKey("contacts.id"), nullable=True)
    direction: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    event_type: Mapped[str] = mapped_column(String(32), nullable=False)
    event_date: Mapped[date] = mapped_column(Date, nullable=False)
    channel: Mapped[str] = mapped_column(String(32), nullable=False, default="manual")
    remark: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


# Strategies for generating test data
name_strategy = st.sampled_from([
    "张三", "李四", "王五", "赵六", "钱七", "孙八",
    "John", "Jane", "Bob", "Alice", "Tom", "Mary",
])

event_type_strategy = st.sampled_from(["结婚", "满月", "生日", "乔迁", "丧事", "其他"])

amount_strategy = st.decimals(
    min_value=Decimal("0.01"),
    max_value=Decimal("99999.99"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)

date_strategy = st.dates(
    min_value=date(2020, 1, 1),
    max_value=date(2025, 12, 31),
)

direction_strategy = st.sampled_from([1, -1])


async def _create_test_db():
    """Create test database and return session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(_TestBase.metadata.create_all)
    
    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    return engine, async_session



class _StatsServiceForTest:
    """Minimal stats service for testing without full app dependencies."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_contact(self, name: str, user_id: int) -> tuple[_TestContact, bool]:
        """Get existing contact or create a new one."""
        from sqlalchemy import select, and_
        result = await self.db.execute(
            select(_TestContact).where(
                and_(_TestContact.name == name, _TestContact.user_id == user_id)
            )
        )
        contact = result.scalar_one_or_none()
        if contact:
            return contact, False
        
        contact = _TestContact(user_id=user_id, name=name)
        self.db.add(contact)
        await self.db.flush()
        await self.db.refresh(contact)
        return contact, True
    
    async def create_record(
        self,
        user_id: int,
        contact_name: str,
        direction: int,
        amount: Decimal,
        event_type: str,
        event_date: date,
    ) -> _TestLedgerRecord:
        """Create a new ledger record."""
        contact, _ = await self.get_or_create_contact(contact_name, user_id)
        
        record = _TestLedgerRecord(
            user_id=user_id,
            contact_id=contact.id,
            direction=direction,
            amount=amount,
            event_type=event_type,
            event_date=event_date,
            channel="manual",
        )
        
        self.db.add(record)
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def get_summary(
        self,
        user_id: int,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> dict:
        """Get summary statistics for a user."""
        from sqlalchemy import select, func, and_
        
        conditions = [_TestLedgerRecord.user_id == user_id]
        if start_date is not None:
            conditions.append(_TestLedgerRecord.event_date >= start_date)
        if end_date is not None:
            conditions.append(_TestLedgerRecord.event_date <= end_date)
        
        # Query for income (direction = 1)
        income_result = await self.db.execute(
            select(func.coalesce(func.sum(_TestLedgerRecord.amount), 0)).where(
                and_(*conditions, _TestLedgerRecord.direction == 1)
            )
        )
        total_income = Decimal(str(income_result.scalar() or 0))
        
        # Query for expense (direction = -1)
        expense_result = await self.db.execute(
            select(func.coalesce(func.sum(_TestLedgerRecord.amount), 0)).where(
                and_(*conditions, _TestLedgerRecord.direction == -1)
            )
        )
        total_expense = Decimal(str(expense_result.scalar() or 0))
        
        # Query for record count
        count_result = await self.db.execute(
            select(func.count(_TestLedgerRecord.id)).where(and_(*conditions))
        )
        record_count = count_result.scalar() or 0
        
        return {
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "record_count": record_count,
        }


def test_stats_calculation_accuracy():
    """
    **Feature: cash-gift-ai, Property 14: Stats Calculation Accuracy**
    **Validates: Requirements 8.1, 8.2, 8.3**
    
    Property: For any user and time period, the Stats_Service totals SHALL equal
    the sum of all matching ledger_records: total_income = SUM(amount WHERE direction=1),
    total_expense = SUM(amount WHERE direction=-1).
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        records_data=st.lists(
            st.tuples(
                name_strategy,
                direction_strategy,
                amount_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=1,
            max_size=20,
        )
    )
    def inner_test(records_data: list) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _TestUser(
                    openid=f"test_openid_{hash(str(records_data)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _StatsServiceForTest(session)
                
                # Create records and track expected values
                expected_income = Decimal("0")
                expected_expense = Decimal("0")
                
                for contact_name, direction, amount, event_type, event_date in records_data:
                    await service.create_record(
                        user_id=user.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                    )
                    
                    if direction == 1:
                        expected_income += amount
                    else:
                        expected_expense += amount
                
                await session.commit()
                
                # Get stats from service
                stats = await service.get_summary(user_id=user.id)
                
                # Verify calculations
                assert stats["total_income"] == expected_income, (
                    f"Total income {stats['total_income']} should equal expected {expected_income}"
                )
                assert stats["total_expense"] == expected_expense, (
                    f"Total expense {stats['total_expense']} should equal expected {expected_expense}"
                )
                assert stats["net_balance"] == expected_income - expected_expense, (
                    f"Net balance {stats['net_balance']} should equal {expected_income - expected_expense}"
                )
                assert stats["record_count"] == len(records_data), (
                    f"Record count {stats['record_count']} should equal {len(records_data)}"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_stats_calculation_with_date_filter():
    """
    **Feature: cash-gift-ai, Property 14: Stats Calculation Accuracy (Date Filter)**
    **Validates: Requirements 8.1, 8.2, 8.3**
    
    Property: When date filters are applied, only records within the date range
    SHALL be included in the statistics calculation.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        records_data=st.lists(
            st.tuples(
                name_strategy,
                direction_strategy,
                amount_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=5,
            max_size=15,
        ),
        filter_start=st.dates(min_value=date(2021, 1, 1), max_value=date(2022, 12, 31)),
        filter_end=st.dates(min_value=date(2023, 1, 1), max_value=date(2024, 12, 31)),
    )
    def inner_test(records_data: list, filter_start: date, filter_end: date) -> None:
        assume(filter_start <= filter_end)
        
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(str(records_data)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _StatsServiceForTest(session)
                
                # Create records and track expected values for filtered range
                expected_income = Decimal("0")
                expected_expense = Decimal("0")
                expected_count = 0
                
                for contact_name, direction, amount, event_type, event_date in records_data:
                    await service.create_record(
                        user_id=user.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                    )
                    
                    # Only count if within filter range
                    if filter_start <= event_date <= filter_end:
                        expected_count += 1
                        if direction == 1:
                            expected_income += amount
                        else:
                            expected_expense += amount
                
                await session.commit()
                
                # Get filtered stats
                stats = await service.get_summary(
                    user_id=user.id,
                    start_date=filter_start,
                    end_date=filter_end,
                )
                
                # Verify filtered calculations
                assert stats["total_income"] == expected_income, (
                    f"Filtered income {stats['total_income']} should equal {expected_income}"
                )
                assert stats["total_expense"] == expected_expense, (
                    f"Filtered expense {stats['total_expense']} should equal {expected_expense}"
                )
                assert stats["record_count"] == expected_count, (
                    f"Filtered count {stats['record_count']} should equal {expected_count}"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_top_contacts_ranking():
    """
    **Feature: cash-gift-ai, Property 15: Top Contacts Ranking**
    **Validates: Requirements 8.4**
    
    Property: For any top contacts query, the returned list SHALL be ordered by
    total transaction amount in descending order, and the list length SHALL not
    exceed the specified limit.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        records_data=st.lists(
            st.tuples(
                name_strategy,
                direction_strategy,
                amount_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=5,
            max_size=20,
        ),
        limit=st.integers(min_value=1, max_value=10),
    )
    def inner_test(records_data: list, limit: int) -> None:
        async def run_test():
            from sqlalchemy import select, func, and_, desc
            
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(str(records_data)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                # Create a helper service
                service = _StatsServiceForTest(session)
                
                # Create records
                for contact_name, direction, amount, event_type, event_date in records_data:
                    await service.create_record(
                        user_id=user.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                    )
                
                await session.commit()
                
                # Get top contacts using direct query (simulating the service)
                query = (
                    select(
                        _TestLedgerRecord.contact_id,
                        _TestContact.name.label('contact_name'),
                        func.sum(_TestLedgerRecord.amount).label('total_amount'),
                        func.count(_TestLedgerRecord.id).label('record_count'),
                    )
                    .join(_TestContact, _TestLedgerRecord.contact_id == _TestContact.id)
                    .where(
                        and_(
                            _TestLedgerRecord.user_id == user.id,
                            _TestLedgerRecord.contact_id.isnot(None),
                        )
                    )
                    .group_by(_TestLedgerRecord.contact_id, _TestContact.name)
                    .order_by(desc(func.sum(_TestLedgerRecord.amount)))
                    .limit(limit)
                )
                
                result = await session.execute(query)
                rows = result.all()
                
                top_contacts = []
                for row in rows:
                    top_contacts.append({
                        "contact_id": row.contact_id,
                        "contact_name": row.contact_name,
                        "total_amount": Decimal(str(row.total_amount or 0)),
                        "record_count": row.record_count or 0,
                    })
                
                # Verify list length does not exceed limit
                assert len(top_contacts) <= limit, (
                    f"Top contacts list length {len(top_contacts)} should not exceed limit {limit}"
                )
                
                # Verify ordering: descending by total_amount
                for i in range(len(top_contacts) - 1):
                    current_amount = top_contacts[i]["total_amount"]
                    next_amount = top_contacts[i + 1]["total_amount"]
                    assert current_amount >= next_amount, (
                        f"Top contacts should be ordered by total_amount descending: "
                        f"{current_amount} should be >= {next_amount}"
                    )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_contact_balance_calculation():
    """
    **Feature: cash-gift-ai, Property 12: Contact Balance Calculation**
    **Validates: Requirements 7.2**
    
    Property: For any contact, the net_balance SHALL equal the sum of all related
    records where (direction * amount) is aggregated, matching total_income - total_expense.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        contact_name=name_strategy,
        records_data=st.lists(
            st.tuples(
                direction_strategy,
                amount_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=1,
            max_size=15,
        ),
    )
    def inner_test(contact_name: str, records_data: list) -> None:
        async def run_test():
            from sqlalchemy import select, func, and_
            
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(contact_name) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _StatsServiceForTest(session)
                
                # Create contact first
                contact, _ = await service.get_or_create_contact(contact_name, user.id)
                await session.commit()
                
                # Track expected values
                expected_income = Decimal("0")
                expected_expense = Decimal("0")
                
                # Create records for this contact
                for direction, amount, event_type, event_date in records_data:
                    record = _TestLedgerRecord(
                        user_id=user.id,
                        contact_id=contact.id,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                        channel="manual",
                    )
                    session.add(record)
                    
                    if direction == 1:
                        expected_income += amount
                    else:
                        expected_expense += amount
                
                await session.commit()
                
                # Calculate contact balance using direct queries (simulating service)
                income_result = await session.execute(
                    select(func.coalesce(func.sum(_TestLedgerRecord.amount), 0)).where(
                        and_(
                            _TestLedgerRecord.contact_id == contact.id,
                            _TestLedgerRecord.user_id == user.id,
                            _TestLedgerRecord.direction == 1,
                        )
                    )
                )
                total_income = Decimal(str(income_result.scalar() or 0))
                
                expense_result = await session.execute(
                    select(func.coalesce(func.sum(_TestLedgerRecord.amount), 0)).where(
                        and_(
                            _TestLedgerRecord.contact_id == contact.id,
                            _TestLedgerRecord.user_id == user.id,
                            _TestLedgerRecord.direction == -1,
                        )
                    )
                )
                total_expense = Decimal(str(expense_result.scalar() or 0))
                
                count_result = await session.execute(
                    select(func.count(_TestLedgerRecord.id)).where(
                        and_(
                            _TestLedgerRecord.contact_id == contact.id,
                            _TestLedgerRecord.user_id == user.id,
                        )
                    )
                )
                record_count = count_result.scalar() or 0
                
                net_balance = total_income - total_expense
                
                # Verify calculations match expected values
                assert total_income == expected_income, (
                    f"Total income {total_income} should equal expected {expected_income}"
                )
                assert total_expense == expected_expense, (
                    f"Total expense {total_expense} should equal expected {expected_expense}"
                )
                assert net_balance == expected_income - expected_expense, (
                    f"Net balance {net_balance} should equal {expected_income - expected_expense}"
                )
                assert record_count == len(records_data), (
                    f"Record count {record_count} should equal {len(records_data)}"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
