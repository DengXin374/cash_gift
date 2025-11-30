"""Property-based tests for contact merge integrity.

**Feature: cash-gift-ai, Property 13: Contact Merge Integrity**
**Validates: Requirements 7.4**

This test verifies that for any contact merge operation, all ledger_records
previously linked to source contacts SHALL be updated to reference the target
contact_id, and source contacts SHALL be deleted.
"""
import asyncio
from datetime import datetime, date
from decimal import Decimal
from typing import List

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from sqlalchemy import Integer, String, SmallInteger, DateTime, Date, ForeignKey, Numeric, select, and_
from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker,
)
from sqlalchemy.orm import Mapped, mapped_column, DeclarativeBase
from sqlalchemy.pool import StaticPool


# Create a separate Base for testing
class _MergeTestBase(DeclarativeBase):
    """Base class for test models."""
    pass


class _MergeTestUser(_MergeTestBase):
    """Test user model."""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    openid: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    nickname: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)


class _MergeTestContact(_MergeTestBase):
    """Test contact model."""
    __tablename__ = "contacts"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(64), nullable=False)
    relation_type: Mapped[str | None] = mapped_column(String(32), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)



class _MergeTestLedgerRecord(_MergeTestBase):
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


class _MergeContactService:
    """Contact service for merge testing."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_contact_by_id(self, contact_id: int, user_id: int) -> _MergeTestContact | None:
        """Get a contact by ID for a specific user."""
        result = await self.db.execute(
            select(_MergeTestContact).where(
                and_(_MergeTestContact.id == contact_id, _MergeTestContact.user_id == user_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def merge_contacts(
        self, user_id: int, source_ids: List[int], target_id: int
    ) -> tuple[_MergeTestContact, int]:
        """Merge multiple contacts into one."""
        # Validate target contact exists
        target = await self.get_contact_by_id(target_id, user_id)
        if not target:
            raise ValueError(f"Target contact with ID {target_id} not found")
        
        if target_id in source_ids:
            raise ValueError("Target contact cannot be in source contacts list")
        
        # Validate all source contacts exist
        source_contacts = []
        for source_id in source_ids:
            source = await self.get_contact_by_id(source_id, user_id)
            if not source:
                raise ValueError(f"Source contact with ID {source_id} not found")
            source_contacts.append(source)
        
        # Update all ledger records from source contacts to target contact
        records_updated = 0
        for source in source_contacts:
            result = await self.db.execute(
                select(_MergeTestLedgerRecord).where(
                    and_(
                        _MergeTestLedgerRecord.contact_id == source.id,
                        _MergeTestLedgerRecord.user_id == user_id,
                    )
                )
            )
            records = result.scalars().all()
            
            for record in records:
                record.contact_id = target.id
                records_updated += 1
            
            # Delete the source contact
            await self.db.delete(source)
        
        await self.db.flush()
        await self.db.refresh(target)
        
        return target, records_updated


async def _create_merge_test_db():
    """Create test database and return session."""
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    
    async with engine.begin() as conn:
        await conn.run_sync(_MergeTestBase.metadata.create_all)
    
    async_session = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    return engine, async_session



# Strategies for generating test data
num_source_contacts_strategy = st.integers(min_value=1, max_value=3)
num_records_per_contact_strategy = st.integers(min_value=0, max_value=5)


def test_contact_merge_integrity_property():
    """
    **Feature: cash-gift-ai, Property 13: Contact Merge Integrity**
    **Validates: Requirements 7.4**
    
    Property: For any contact merge operation, all ledger_records previously
    linked to source contacts SHALL be updated to reference the target contact_id,
    and source contacts SHALL be deleted.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        num_source_contacts=num_source_contacts_strategy,
        num_records_per_contact=num_records_per_contact_strategy,
    )
    def inner_test(num_source_contacts: int, num_records_per_contact: int) -> None:
        async def run_test():
            engine, async_session = await _create_merge_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _MergeTestUser(
                    openid=f"test_user_{num_source_contacts}_{num_records_per_contact}",
                    nickname="Test User",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                # Create target contact
                target_contact = _MergeTestContact(
                    user_id=user.id,
                    name="Target Contact",
                )
                session.add(target_contact)
                await session.commit()
                await session.refresh(target_contact)
                
                # Create source contacts with records
                source_contacts = []
                all_source_record_ids = []
                
                for i in range(num_source_contacts):
                    source = _MergeTestContact(
                        user_id=user.id,
                        name=f"Source Contact {i}",
                    )
                    session.add(source)
                    await session.commit()
                    await session.refresh(source)
                    source_contacts.append(source)
                    
                    # Create records for this source contact
                    for j in range(num_records_per_contact):
                        record = _MergeTestLedgerRecord(
                            user_id=user.id,
                            contact_id=source.id,
                            direction=1 if j % 2 == 0 else -1,
                            amount=Decimal("100.00"),
                            event_type="结婚",
                            event_date=date(2024, 1, 1),
                            channel="manual",
                        )
                        session.add(record)
                        await session.commit()
                        await session.refresh(record)
                        all_source_record_ids.append(record.id)
                
                source_ids = [c.id for c in source_contacts]
                total_expected_records = num_source_contacts * num_records_per_contact
                
                # Perform merge
                service = _MergeContactService(session)
                merged_target, records_updated = await service.merge_contacts(
                    user_id=user.id,
                    source_ids=source_ids,
                    target_id=target_contact.id,
                )
                await session.commit()
                
                # Verify: records_updated count matches expected
                assert records_updated == total_expected_records, \
                    f"Expected {total_expected_records} records updated, got {records_updated}"
                
                # Verify: all source records now point to target contact
                for record_id in all_source_record_ids:
                    result = await session.execute(
                        select(_MergeTestLedgerRecord).where(
                            _MergeTestLedgerRecord.id == record_id
                        )
                    )
                    record = result.scalar_one_or_none()
                    assert record is not None, f"Record {record_id} should still exist"
                    assert record.contact_id == target_contact.id, \
                        f"Record {record_id} should point to target contact"
                
                # Verify: source contacts are deleted
                for source_id in source_ids:
                    result = await session.execute(
                        select(_MergeTestContact).where(
                            _MergeTestContact.id == source_id
                        )
                    )
                    source = result.scalar_one_or_none()
                    assert source is None, f"Source contact {source_id} should be deleted"
                
                # Verify: target contact still exists
                result = await session.execute(
                    select(_MergeTestContact).where(
                        _MergeTestContact.id == target_contact.id
                    )
                )
                target = result.scalar_one_or_none()
                assert target is not None, "Target contact should still exist"
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_contact_merge_preserves_record_data():
    """
    **Feature: cash-gift-ai, Property 13: Contact Merge Integrity**
    **Validates: Requirements 7.4**
    
    Property: After merge, all record data (amount, direction, event_type, etc.)
    should be preserved, only contact_id should change.
    """
    
    @settings(max_examples=30, suppress_health_check=[HealthCheck.too_slow])
    @given(
        amount=st.decimals(min_value=Decimal("0.01"), max_value=Decimal("9999.99"), places=2),
        direction=st.sampled_from([1, -1]),
        event_type=st.sampled_from(["结婚", "满月", "生日", "乔迁"]),
    )
    def inner_test(amount: Decimal, direction: int, event_type: str) -> None:
        async def run_test():
            engine, async_session = await _create_merge_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _MergeTestUser(
                    openid=f"test_user_{hash((amount, direction, event_type)) % 10000}",
                    nickname="Test User",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                # Create target and source contacts
                target = _MergeTestContact(user_id=user.id, name="Target")
                source = _MergeTestContact(user_id=user.id, name="Source")
                session.add_all([target, source])
                await session.commit()
                await session.refresh(target)
                await session.refresh(source)
                
                # Create record with specific data
                record = _MergeTestLedgerRecord(
                    user_id=user.id,
                    contact_id=source.id,
                    direction=direction,
                    amount=amount,
                    event_type=event_type,
                    event_date=date(2024, 6, 15),
                    channel="manual",
                    remark="Test remark",
                )
                session.add(record)
                await session.commit()
                await session.refresh(record)
                
                original_record_id = record.id
                
                # Perform merge
                service = _MergeContactService(session)
                await service.merge_contacts(
                    user_id=user.id,
                    source_ids=[source.id],
                    target_id=target.id,
                )
                await session.commit()
                
                # Verify record data is preserved
                result = await session.execute(
                    select(_MergeTestLedgerRecord).where(
                        _MergeTestLedgerRecord.id == original_record_id
                    )
                )
                merged_record = result.scalar_one()
                
                assert merged_record.contact_id == target.id, "Contact should be updated"
                assert merged_record.amount == amount, "Amount should be preserved"
                assert merged_record.direction == direction, "Direction should be preserved"
                assert merged_record.event_type == event_type, "Event type should be preserved"
                assert merged_record.event_date == date(2024, 6, 15), "Event date should be preserved"
                assert merged_record.remark == "Test remark", "Remark should be preserved"
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
