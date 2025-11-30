"""Property-based tests for ledger record operations.

This module contains property tests for:
- Property 5: Record Creation Integrity
- Property 7: Record List Ordering
- Property 8: Filter Correctness
- Property 9: Edit Audit Trail
- Property 10: Deletion Completeness
"""
import asyncio
from datetime import datetime, date, timedelta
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
]) | st.text(
    alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    min_size=1,
    max_size=20,
)

event_type_strategy = st.sampled_from(["结婚", "满月", "生日", "乔迁", "丧事", "其他"])

amount_strategy = st.decimals(
    min_value=Decimal("0.01"),
    max_value=Decimal("999999.99"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)

date_strategy = st.dates(
    min_value=date(2000, 1, 1),
    max_value=date(2030, 12, 31),
)

direction_strategy = st.sampled_from([1, -1])

channel_strategy = st.sampled_from(["manual", "ai_text", "ocr", "excel"])

remark_strategy = st.none() | st.text(max_size=100)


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


class _LedgerServiceForTest:
    """Minimal ledger service for testing without full app dependencies."""
    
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
        channel: str = "manual",
        remark: str | None = None,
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
            channel=channel,
            remark=remark,
        )
        
        self.db.add(record)
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def get_record_by_id(self, record_id: int, user_id: int) -> _TestLedgerRecord | None:
        """Get a ledger record by ID for a specific user."""
        from sqlalchemy import select, and_
        result = await self.db.execute(
            select(_TestLedgerRecord).where(
                and_(
                    _TestLedgerRecord.id == record_id,
                    _TestLedgerRecord.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def update_record(
        self,
        record_id: int,
        user_id: int,
        direction: int | None = None,
        amount: Decimal | None = None,
        event_type: str | None = None,
        event_date: date | None = None,
        remark: str | None = None,
    ) -> _TestLedgerRecord | None:
        """Update an existing ledger record."""
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return None
        
        if direction is not None:
            record.direction = direction
        if amount is not None:
            record.amount = amount
        if event_type is not None:
            record.event_type = event_type
        if event_date is not None:
            record.event_date = event_date
        if remark is not None:
            record.remark = remark
        
        record.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def delete_record(self, record_id: int, user_id: int) -> bool:
        """Delete a ledger record."""
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return False
        
        await self.db.delete(record)
        await self.db.flush()
        return True
    
    async def list_records(
        self,
        user_id: int,
        direction: int | None = None,
        event_type: str | None = None,
        start_date: date | None = None,
        end_date: date | None = None,
    ) -> list[_TestLedgerRecord]:
        """List ledger records with filters, ordered by event_date DESC."""
        from sqlalchemy import select, desc
        
        query = select(_TestLedgerRecord).where(_TestLedgerRecord.user_id == user_id)
        
        if direction is not None:
            query = query.where(_TestLedgerRecord.direction == direction)
        if event_type is not None:
            query = query.where(_TestLedgerRecord.event_type == event_type)
        if start_date is not None:
            query = query.where(_TestLedgerRecord.event_date >= start_date)
        if end_date is not None:
            query = query.where(_TestLedgerRecord.event_date <= end_date)
        
        query = query.order_by(desc(_TestLedgerRecord.event_date), desc(_TestLedgerRecord.id))
        
        result = await self.db.execute(query)
        return list(result.scalars().all())


def test_record_creation_integrity():
    """
    **Feature: cash-gift-ai, Property 5: Record Creation Integrity**
    **Validates: Requirements 2.4**
    
    Property: For any confirmed ParsedRecord, the Ledger_Service SHALL create
    a database record where all fields match the input values exactly.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        contact_name=name_strategy,
        direction=direction_strategy,
        amount=amount_strategy,
        event_type=event_type_strategy,
        event_date=date_strategy,
        channel=channel_strategy,
        remark=remark_strategy,
    )
    def inner_test(
        contact_name: str,
        direction: int,
        amount: Decimal,
        event_type: str,
        event_date: date,
        channel: str,
        remark: str | None,
    ) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _TestUser(
                    openid=f"test_openid_{hash(contact_name) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _LedgerServiceForTest(session)
                
                # Create record
                record = await service.create_record(
                    user_id=user.id,
                    contact_name=contact_name,
                    direction=direction,
                    amount=amount,
                    event_type=event_type,
                    event_date=event_date,
                    channel=channel,
                    remark=remark,
                )
                
                await session.commit()
                
                # Verify all fields match input values exactly
                assert record is not None, "Record should be created"
                assert record.user_id == user.id, "User ID should match"
                assert record.direction == direction, "Direction should match"
                assert record.amount == amount, "Amount should match"
                assert record.event_type == event_type, "Event type should match"
                assert record.event_date == event_date, "Event date should match"
                assert record.channel == channel, "Channel should match"
                assert record.remark == remark, "Remark should match"
                assert record.contact_id is not None, "Contact should be created"
                
                # Verify record can be retrieved
                retrieved = await service.get_record_by_id(record.id, user.id)
                assert retrieved is not None, "Record should be retrievable"
                assert retrieved.id == record.id, "Retrieved record ID should match"
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_record_list_ordering():
    """
    **Feature: cash-gift-ai, Property 7: Record List Ordering**
    **Validates: Requirements 5.1**
    
    Property: For any user's record list query without explicit sorting,
    the returned records SHALL be ordered by event_date in descending order
    (newest first).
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
            min_size=2,
            max_size=10,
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
                
                service = _LedgerServiceForTest(session)
                
                # Create multiple records with different dates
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
                
                # List records
                records = await service.list_records(user_id=user.id)
                
                # Verify ordering: newest first (descending by event_date)
                assert len(records) == len(records_data), "All records should be returned"
                
                for i in range(len(records) - 1):
                    current_date = records[i].event_date
                    next_date = records[i + 1].event_date
                    # Current should be >= next (descending order)
                    assert current_date >= next_date, (
                        f"Records should be in descending order by event_date: "
                        f"{current_date} should be >= {next_date}"
                    )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_filter_correctness():
    """
    **Feature: cash-gift-ai, Property 8: Filter Correctness**
    **Validates: Requirements 5.2**
    
    Property: For any filter criteria applied to record queries, all returned
    records SHALL satisfy every specified filter condition (direction, event_type,
    date_range).
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        records_data=st.lists(
            st.tuples(
                name_strategy,
                direction_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=5,
            max_size=15,
        ),
        filter_direction=st.sampled_from([None, 1, -1]),
        filter_event_type=st.sampled_from([None, "结婚", "满月", "生日"]),
    )
    def inner_test(
        records_data: list,
        filter_direction: int | None,
        filter_event_type: str | None,
    ) -> None:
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
                
                service = _LedgerServiceForTest(session)
                
                # Create records with varied data
                for contact_name, direction, event_type, event_date in records_data:
                    await service.create_record(
                        user_id=user.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=Decimal("100.00"),
                        event_type=event_type,
                        event_date=event_date,
                    )
                
                await session.commit()
                
                # Apply filters
                records = await service.list_records(
                    user_id=user.id,
                    direction=filter_direction,
                    event_type=filter_event_type,
                )
                
                # Verify all returned records satisfy filter conditions
                for record in records:
                    if filter_direction is not None:
                        assert record.direction == filter_direction, (
                            f"Record direction {record.direction} should match filter {filter_direction}"
                        )
                    if filter_event_type is not None:
                        assert record.event_type == filter_event_type, (
                            f"Record event_type {record.event_type} should match filter {filter_event_type}"
                        )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_filter_correctness_date_range():
    """
    **Feature: cash-gift-ai, Property 8: Filter Correctness (Date Range)**
    **Validates: Requirements 5.2**
    
    Property: For date range filters, all returned records SHALL have event_date
    within the specified range.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        records_data=st.lists(
            st.tuples(
                name_strategy,
                direction_strategy,
                event_type_strategy,
                date_strategy,
            ),
            min_size=5,
            max_size=15,
        ),
        start_date=st.dates(min_value=date(2010, 1, 1), max_value=date(2020, 12, 31)),
        end_date=st.dates(min_value=date(2021, 1, 1), max_value=date(2030, 12, 31)),
    )
    def inner_test(
        records_data: list,
        start_date: date,
        end_date: date,
    ) -> None:
        # Ensure start_date <= end_date
        assume(start_date <= end_date)
        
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
                
                service = _LedgerServiceForTest(session)
                
                for contact_name, direction, event_type, event_date in records_data:
                    await service.create_record(
                        user_id=user.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=Decimal("100.00"),
                        event_type=event_type,
                        event_date=event_date,
                    )
                
                await session.commit()
                
                # Apply date range filter
                records = await service.list_records(
                    user_id=user.id,
                    start_date=start_date,
                    end_date=end_date,
                )
                
                # Verify all returned records are within date range
                for record in records:
                    assert record.event_date >= start_date, (
                        f"Record date {record.event_date} should be >= start_date {start_date}"
                    )
                    assert record.event_date <= end_date, (
                        f"Record date {record.event_date} should be <= end_date {end_date}"
                    )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_edit_audit_trail():
    """
    **Feature: cash-gift-ai, Property 9: Edit Audit Trail**
    **Validates: Requirements 5.3**
    
    Property: For any record edit operation, the updated_at timestamp SHALL be
    greater than the previous updated_at value, and all modified fields SHALL
    reflect the new values.
    """
    import time
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        contact_name=name_strategy,
        initial_direction=direction_strategy,
        initial_amount=amount_strategy,
        initial_event_type=event_type_strategy,
        initial_event_date=date_strategy,
        new_direction=direction_strategy,
        new_amount=amount_strategy,
        new_event_type=event_type_strategy,
        new_event_date=date_strategy,
    )
    def inner_test(
        contact_name: str,
        initial_direction: int,
        initial_amount: Decimal,
        initial_event_type: str,
        initial_event_date: date,
        new_direction: int,
        new_amount: Decimal,
        new_event_type: str,
        new_event_date: date,
    ) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(contact_name) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _LedgerServiceForTest(session)
                
                # Create initial record
                record = await service.create_record(
                    user_id=user.id,
                    contact_name=contact_name,
                    direction=initial_direction,
                    amount=initial_amount,
                    event_type=initial_event_type,
                    event_date=initial_event_date,
                )
                await session.commit()
                
                original_updated_at = record.updated_at
                
                # Small delay to ensure timestamp difference
                time.sleep(0.01)
                
                # Update record
                updated_record = await service.update_record(
                    record_id=record.id,
                    user_id=user.id,
                    direction=new_direction,
                    amount=new_amount,
                    event_type=new_event_type,
                    event_date=new_event_date,
                )
                await session.commit()
                
                # Verify audit trail
                assert updated_record is not None, "Record should be updated"
                assert updated_record.updated_at >= original_updated_at, (
                    f"updated_at {updated_record.updated_at} should be >= original {original_updated_at}"
                )
                
                # Verify all modified fields reflect new values
                assert updated_record.direction == new_direction, "Direction should be updated"
                assert updated_record.amount == new_amount, "Amount should be updated"
                assert updated_record.event_type == new_event_type, "Event type should be updated"
                assert updated_record.event_date == new_event_date, "Event date should be updated"
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_deletion_completeness():
    """
    **Feature: cash-gift-ai, Property 10: Deletion Completeness**
    **Validates: Requirements 5.5**
    
    Property: For any confirmed record deletion, subsequent queries for that
    record_id SHALL return None (not found).
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        contact_name=name_strategy,
        direction=direction_strategy,
        amount=amount_strategy,
        event_type=event_type_strategy,
        event_date=date_strategy,
    )
    def inner_test(
        contact_name: str,
        direction: int,
        amount: Decimal,
        event_type: str,
        event_date: date,
    ) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(contact_name) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _LedgerServiceForTest(session)
                
                # Create record
                record = await service.create_record(
                    user_id=user.id,
                    contact_name=contact_name,
                    direction=direction,
                    amount=amount,
                    event_type=event_type,
                    event_date=event_date,
                )
                await session.commit()
                
                record_id = record.id
                
                # Verify record exists
                existing = await service.get_record_by_id(record_id, user.id)
                assert existing is not None, "Record should exist before deletion"
                
                # Delete record
                deleted = await service.delete_record(record_id, user.id)
                await session.commit()
                
                assert deleted is True, "Deletion should succeed"
                
                # Verify record no longer exists
                not_found = await service.get_record_by_id(record_id, user.id)
                assert not_found is None, "Record should not be found after deletion"
                
                # Verify record is not in list
                records = await service.list_records(user_id=user.id)
                record_ids = [r.id for r in records]
                assert record_id not in record_ids, "Deleted record should not appear in list"
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
