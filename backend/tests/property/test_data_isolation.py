"""Property-based tests for data isolation.

This module contains property tests for:
- Property 16: Data Isolation Enforcement
- Property 17: Cross-User Access Denial
"""
import asyncio
from datetime import datetime, date
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from sqlalchemy import Integer, String, SmallInteger, DateTime, Date, ForeignKey, Numeric
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.pool import StaticPool


class _TestBase(DeclarativeBase):
    """Base class for test models."""
    pass


class _TestUser(_TestBase):
    """Test user model."""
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


# Strategies
name_strategy = st.sampled_from([
    "张三", "李四", "王五", "赵六", "John", "Jane", "Bob", "Alice",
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
    """Minimal ledger service for testing data isolation."""
    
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
    
    async def get_record_by_id(self, record_id: int, user_id: int) -> _TestLedgerRecord | None:
        """Get a ledger record by ID for a specific user (data isolation)."""
        from sqlalchemy import select, and_
        result = await self.db.execute(
            select(_TestLedgerRecord).where(
                and_(
                    _TestLedgerRecord.id == record_id,
                    _TestLedgerRecord.user_id == user_id  # Data isolation
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def list_records(self, user_id: int) -> list[_TestLedgerRecord]:
        """List ledger records for a specific user (data isolation)."""
        from sqlalchemy import select, desc
        
        query = select(_TestLedgerRecord).where(
            _TestLedgerRecord.user_id == user_id  # Data isolation
        ).order_by(desc(_TestLedgerRecord.event_date))
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update_record(
        self,
        record_id: int,
        user_id: int,
        amount: Decimal | None = None,
    ) -> _TestLedgerRecord | None:
        """Update a record (with data isolation check)."""
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return None
        
        if amount is not None:
            record.amount = amount
        
        record.updated_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def delete_record(self, record_id: int, user_id: int) -> bool:
        """Delete a record (with data isolation check)."""
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return False
        
        await self.db.delete(record)
        await self.db.flush()
        return True


def test_data_isolation_enforcement():
    """
    **Feature: cash-gift-ai, Property 16: Data Isolation Enforcement**
    **Validates: Requirements 14.1, 14.2, 14.4, 14.5**
    
    Property: For any API request with authenticated user_id, all returned
    ledger_records SHALL have user_id matching the authenticated user, and
    no records from other users SHALL be included.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user1_records=st.lists(
            st.tuples(name_strategy, direction_strategy, amount_strategy, event_type_strategy, date_strategy),
            min_size=1,
            max_size=5,
        ),
        user2_records=st.lists(
            st.tuples(name_strategy, direction_strategy, amount_strategy, event_type_strategy, date_strategy),
            min_size=1,
            max_size=5,
        ),
    )
    def inner_test(user1_records: list, user2_records: list) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create two users
                user1 = _TestUser(openid="user1_openid", status=1)
                user2 = _TestUser(openid="user2_openid", status=1)
                session.add_all([user1, user2])
                await session.commit()
                await session.refresh(user1)
                await session.refresh(user2)
                
                service = _LedgerServiceForTest(session)
                
                # Create records for user1
                for contact_name, direction, amount, event_type, event_date in user1_records:
                    await service.create_record(
                        user_id=user1.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                    )
                
                # Create records for user2
                for contact_name, direction, amount, event_type, event_date in user2_records:
                    await service.create_record(
                        user_id=user2.id,
                        contact_name=contact_name,
                        direction=direction,
                        amount=amount,
                        event_type=event_type,
                        event_date=event_date,
                    )
                
                await session.commit()
                
                # Query records for user1
                user1_result = await service.list_records(user_id=user1.id)
                
                # Verify all returned records belong to user1
                assert len(user1_result) == len(user1_records), (
                    f"User1 should have {len(user1_records)} records, got {len(user1_result)}"
                )
                for record in user1_result:
                    assert record.user_id == user1.id, (
                        f"All records should belong to user1, but found user_id={record.user_id}"
                    )
                
                # Query records for user2
                user2_result = await service.list_records(user_id=user2.id)
                
                # Verify all returned records belong to user2
                assert len(user2_result) == len(user2_records), (
                    f"User2 should have {len(user2_records)} records, got {len(user2_result)}"
                )
                for record in user2_result:
                    assert record.user_id == user2.id, (
                        f"All records should belong to user2, but found user_id={record.user_id}"
                    )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()



def test_cross_user_access_denial():
    """
    **Feature: cash-gift-ai, Property 17: Cross-User Access Denial**
    **Validates: Requirements 14.3**
    
    Property: For any API request attempting to access resources belonging to
    a different user_id (without share permission), the system SHALL deny access
    (return None for get operations, False for delete operations).
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        contact_name=name_strategy,
        direction=direction_strategy,
        amount=amount_strategy,
        event_type=event_type_strategy,
        event_date=date_strategy,
        new_amount=amount_strategy,
    )
    def inner_test(
        contact_name: str,
        direction: int,
        amount: Decimal,
        event_type: str,
        event_date: date,
        new_amount: Decimal,
    ) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create two users
                user1 = _TestUser(openid="user1_openid", status=1)
                user2 = _TestUser(openid="user2_openid", status=1)
                session.add_all([user1, user2])
                await session.commit()
                await session.refresh(user1)
                await session.refresh(user2)
                
                service = _LedgerServiceForTest(session)
                
                # Create record for user1
                record = await service.create_record(
                    user_id=user1.id,
                    contact_name=contact_name,
                    direction=direction,
                    amount=amount,
                    event_type=event_type,
                    event_date=event_date,
                )
                await session.commit()
                
                record_id = record.id
                
                # User2 tries to access user1's record - should be denied
                cross_access = await service.get_record_by_id(record_id, user2.id)
                assert cross_access is None, (
                    "Cross-user access should be denied (get should return None)"
                )
                
                # User2 tries to update user1's record - should be denied
                cross_update = await service.update_record(
                    record_id=record_id,
                    user_id=user2.id,
                    amount=new_amount,
                )
                assert cross_update is None, (
                    "Cross-user update should be denied (update should return None)"
                )
                
                # Verify original record is unchanged
                original = await service.get_record_by_id(record_id, user1.id)
                assert original is not None, "Original record should still exist"
                assert original.amount == amount, "Original amount should be unchanged"
                
                # User2 tries to delete user1's record - should be denied
                cross_delete = await service.delete_record(record_id, user2.id)
                assert cross_delete is False, (
                    "Cross-user delete should be denied (delete should return False)"
                )
                
                # Verify record still exists for user1
                still_exists = await service.get_record_by_id(record_id, user1.id)
                assert still_exists is not None, (
                    "Record should still exist after failed cross-user delete"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
