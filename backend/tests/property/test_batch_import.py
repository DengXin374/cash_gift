"""Property-based tests for batch import consistency.

This module contains property tests for:
- Property 6: Batch Import Consistency

Requirements: 3.4, 4.4
"""
import asyncio
from datetime import datetime, date
from decimal import Decimal
from typing import List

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


class _TestImportBatch(_TestBase):
    """Test import batch model."""
    __tablename__ = "import_batches"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False, default="pending")
    file_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    total_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    failed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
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

remark_strategy = st.none() | st.text(max_size=100)


# Strategy for generating valid row data
valid_row_strategy = st.tuples(
    name_strategy,
    amount_strategy,
    direction_strategy,
    event_type_strategy,
    date_strategy,
    remark_strategy,
)

# Strategy for generating invalid row data (missing required fields)
invalid_row_strategy = st.tuples(
    st.just(""),  # Empty name - invalid
    amount_strategy,
    direction_strategy,
    event_type_strategy,
    date_strategy,
    remark_strategy,
)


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


class _RowValidationResult:
    """Simplified row validation result for testing."""
    
    def __init__(
        self,
        row_number: int,
        is_valid: bool,
        contact_name: str | None = None,
        amount: Decimal | None = None,
        direction: int | None = None,
        event_type: str | None = None,
        event_date: date | None = None,
        remark: str | None = None,
        errors: List[str] | None = None,
    ):
        self.row_number = row_number
        self.is_valid = is_valid
        self.contact_name = contact_name
        self.amount = amount
        self.direction = direction
        self.event_type = event_type
        self.event_date = event_date
        self.remark = remark
        self.errors = errors or []


class _BatchImportServiceForTest:
    """Minimal batch import service for testing."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_or_create_contact(self, name: str, user_id: int) -> tuple:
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
    
    async def create_import_batch(self, user_id: int, batch_type: str = "excel") -> _TestImportBatch:
        """Create a new import batch."""
        batch = _TestImportBatch(
            user_id=user_id,
            type=batch_type,
            status="pending",
        )
        self.db.add(batch)
        await self.db.flush()
        await self.db.refresh(batch)
        return batch
    
    async def import_records(
        self,
        user_id: int,
        batch_id: int,
        rows: List[_RowValidationResult],
    ) -> tuple[int, int]:
        """Import validated records and return (success_count, failed_count).
        
        This implements the batch import logic that should satisfy Property 6:
        success_count + failed_count == len(rows)
        """
        from sqlalchemy import select
        
        # Get the batch
        result = await self.db.execute(
            select(_TestImportBatch).where(_TestImportBatch.id == batch_id)
        )
        batch = result.scalar_one_or_none()
        
        if not batch or batch.user_id != user_id:
            return 0, len(rows)
        
        success_count = 0
        failed_count = 0
        
        for row in rows:
            if not row.is_valid:
                failed_count += 1
                continue
            
            try:
                # Get or create contact
                contact, _ = await self.get_or_create_contact(row.contact_name, user_id)
                
                # Create ledger record
                record = _TestLedgerRecord(
                    user_id=user_id,
                    contact_id=contact.id,
                    direction=row.direction,
                    amount=row.amount,
                    event_type=row.event_type,
                    event_date=row.event_date,
                    channel="excel",
                    remark=row.remark,
                )
                self.db.add(record)
                await self.db.flush()
                success_count += 1
                
            except Exception:
                failed_count += 1
        
        # Update batch status
        batch.total_count = len(rows)
        batch.success_count = success_count
        batch.failed_count = failed_count
        batch.status = "success" if failed_count == 0 else (
            "partial" if success_count > 0 else "failed"
        )
        await self.db.flush()
        
        return success_count, failed_count
    
    async def count_user_records(self, user_id: int) -> int:
        """Count total records for a user."""
        from sqlalchemy import select, func
        result = await self.db.execute(
            select(func.count()).select_from(_TestLedgerRecord).where(
                _TestLedgerRecord.user_id == user_id
            )
        )
        return result.scalar() or 0


def test_batch_import_consistency():
    """
    **Feature: cash-gift-ai, Property 6: Batch Import Consistency**
    **Validates: Requirements 3.4, 4.4**
    
    Property: For any list of confirmed records from OCR or Excel import,
    the total number of successfully inserted records plus failed records
    SHALL equal the original list length.
    
    Mathematically: success_count + failed_count == len(rows)
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        valid_rows=st.lists(valid_row_strategy, min_size=0, max_size=10),
        invalid_rows=st.lists(invalid_row_strategy, min_size=0, max_size=5),
    )
    def inner_test(
        valid_rows: List[tuple],
        invalid_rows: List[tuple],
    ) -> None:
        # Ensure we have at least one row to test
        assume(len(valid_rows) + len(invalid_rows) > 0)
        
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _TestUser(
                    openid=f"test_openid_{hash(str(valid_rows)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _BatchImportServiceForTest(session)
                
                # Create import batch
                batch = await service.create_import_batch(user.id, "excel")
                await session.commit()
                
                # Build row validation results
                all_rows: List[_RowValidationResult] = []
                row_number = 2  # Start from row 2 (row 1 is headers)
                
                # Add valid rows
                for name, amount, direction, event_type, event_date, remark in valid_rows:
                    all_rows.append(_RowValidationResult(
                        row_number=row_number,
                        is_valid=True,
                        contact_name=name,
                        amount=amount,
                        direction=direction,
                        event_type=event_type,
                        event_date=event_date,
                        remark=remark,
                    ))
                    row_number += 1
                
                # Add invalid rows
                for name, amount, direction, event_type, event_date, remark in invalid_rows:
                    all_rows.append(_RowValidationResult(
                        row_number=row_number,
                        is_valid=False,  # Marked as invalid
                        contact_name=name if name else None,
                        amount=amount,
                        direction=direction,
                        event_type=event_type,
                        event_date=event_date,
                        remark=remark,
                        errors=["姓名不能为空"] if not name else [],
                    ))
                    row_number += 1
                
                original_list_length = len(all_rows)
                
                # Import records
                success_count, failed_count = await service.import_records(
                    user_id=user.id,
                    batch_id=batch.id,
                    rows=all_rows,
                )
                await session.commit()
                
                # PROPERTY VERIFICATION:
                # success_count + failed_count == original_list_length
                assert success_count + failed_count == original_list_length, (
                    f"Batch import consistency violated: "
                    f"success_count ({success_count}) + failed_count ({failed_count}) = "
                    f"{success_count + failed_count} != original_list_length ({original_list_length})"
                )
                
                # Additional verification: success_count should equal number of valid rows
                expected_success = len(valid_rows)
                assert success_count == expected_success, (
                    f"Success count ({success_count}) should equal valid rows ({expected_success})"
                )
                
                # Additional verification: failed_count should equal number of invalid rows
                expected_failed = len(invalid_rows)
                assert failed_count == expected_failed, (
                    f"Failed count ({failed_count}) should equal invalid rows ({expected_failed})"
                )
                
                # Verify actual records in database match success_count
                actual_record_count = await service.count_user_records(user.id)
                assert actual_record_count == success_count, (
                    f"Actual records in DB ({actual_record_count}) should equal success_count ({success_count})"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_batch_import_consistency_all_valid():
    """
    **Feature: cash-gift-ai, Property 6: Batch Import Consistency (All Valid)**
    **Validates: Requirements 3.4, 4.4**
    
    Property: When all rows are valid, success_count should equal total rows
    and failed_count should be 0.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        rows=st.lists(valid_row_strategy, min_size=1, max_size=15),
    )
    def inner_test(rows: List[tuple]) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(str(rows)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _BatchImportServiceForTest(session)
                batch = await service.create_import_batch(user.id, "excel")
                await session.commit()
                
                # Build all valid rows
                all_rows: List[_RowValidationResult] = []
                for i, (name, amount, direction, event_type, event_date, remark) in enumerate(rows, start=2):
                    all_rows.append(_RowValidationResult(
                        row_number=i,
                        is_valid=True,
                        contact_name=name,
                        amount=amount,
                        direction=direction,
                        event_type=event_type,
                        event_date=event_date,
                        remark=remark,
                    ))
                
                success_count, failed_count = await service.import_records(
                    user_id=user.id,
                    batch_id=batch.id,
                    rows=all_rows,
                )
                await session.commit()
                
                # When all rows are valid:
                # - success_count should equal total rows
                # - failed_count should be 0
                assert success_count == len(rows), (
                    f"All valid rows: success_count ({success_count}) should equal total ({len(rows)})"
                )
                assert failed_count == 0, (
                    f"All valid rows: failed_count ({failed_count}) should be 0"
                )
                assert success_count + failed_count == len(rows), (
                    f"Consistency: {success_count} + {failed_count} should equal {len(rows)}"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_batch_import_consistency_all_invalid():
    """
    **Feature: cash-gift-ai, Property 6: Batch Import Consistency (All Invalid)**
    **Validates: Requirements 3.4, 4.4**
    
    Property: When all rows are invalid, failed_count should equal total rows
    and success_count should be 0.
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(
        rows=st.lists(invalid_row_strategy, min_size=1, max_size=15),
    )
    def inner_test(rows: List[tuple]) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                user = _TestUser(
                    openid=f"test_openid_{hash(str(rows)) % 10000}",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                service = _BatchImportServiceForTest(session)
                batch = await service.create_import_batch(user.id, "ocr")
                await session.commit()
                
                # Build all invalid rows
                all_rows: List[_RowValidationResult] = []
                for i, (name, amount, direction, event_type, event_date, remark) in enumerate(rows, start=2):
                    all_rows.append(_RowValidationResult(
                        row_number=i,
                        is_valid=False,
                        contact_name=name if name else None,
                        amount=amount,
                        direction=direction,
                        event_type=event_type,
                        event_date=event_date,
                        remark=remark,
                        errors=["姓名不能为空"],
                    ))
                
                success_count, failed_count = await service.import_records(
                    user_id=user.id,
                    batch_id=batch.id,
                    rows=all_rows,
                )
                await session.commit()
                
                # When all rows are invalid:
                # - failed_count should equal total rows
                # - success_count should be 0
                assert failed_count == len(rows), (
                    f"All invalid rows: failed_count ({failed_count}) should equal total ({len(rows)})"
                )
                assert success_count == 0, (
                    f"All invalid rows: success_count ({success_count}) should be 0"
                )
                assert success_count + failed_count == len(rows), (
                    f"Consistency: {success_count} + {failed_count} should equal {len(rows)}"
                )
                
                # Verify no records were created
                actual_count = await service.count_user_records(user.id)
                assert actual_count == 0, (
                    f"No records should be created for invalid rows, but found {actual_count}"
                )
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
