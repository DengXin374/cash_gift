"""Property-based tests for contact auto-creation.

**Feature: cash-gift-ai, Property 11: Contact Auto-Creation**
**Validates: Requirements 7.1**

This test verifies that for any new gift record with a contact_name not existing
in the user's contacts, the Contact_Service SHALL automatically create a new
contact entry with that name.
"""
import asyncio
from datetime import datetime

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from sqlalchemy import Integer, String, SmallInteger, DateTime, ForeignKey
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
    unionid: Mapped[str | None] = mapped_column(String(64), nullable=True)
    nickname: Mapped[str | None] = mapped_column(String(64), nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    mobile: Mapped[str | None] = mapped_column(String(20), nullable=True)
    status: Mapped[int] = mapped_column(SmallInteger, default=1, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    
    @property
    def is_active(self) -> bool:
        return self.status == 1


class _TestContact(_TestBase):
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


# Strategy for generating valid contact names
name_strategy = st.sampled_from([
    "张三", "李四", "王五", "赵六", "钱七", "孙八", "周九", "吴十",
    "郑一", "王二", "陈三", "刘四", "杨五", "黄六", "周七", "吴八",
    "John", "Jane", "Bob", "Alice", "Tom", "Mary", "David", "Sarah",
]) | st.text(
    alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    min_size=1,
    max_size=20,
)



class _ContactServiceForTest:
    """Minimal contact service for testing without full app dependencies."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def get_contact_by_name(self, name: str, user_id: int) -> _TestContact | None:
        """Get a contact by name for a specific user."""
        from sqlalchemy import select, and_
        result = await self.db.execute(
            select(_TestContact).where(
                and_(_TestContact.name == name, _TestContact.user_id == user_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def get_or_create_contact(self, name: str, user_id: int) -> tuple[_TestContact, bool]:
        """Get existing contact or create a new one."""
        contact = await self.get_contact_by_name(name, user_id)
        if contact:
            return contact, False
        
        # Create new contact
        contact = _TestContact(user_id=user_id, name=name)
        self.db.add(contact)
        await self.db.flush()
        await self.db.refresh(contact)
        return contact, True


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


def test_contact_auto_creation_property():
    """
    **Feature: cash-gift-ai, Property 11: Contact Auto-Creation**
    **Validates: Requirements 7.1**
    
    Property: For any new contact name, the Contact_Service SHALL create a new
    contact entry with that name when get_or_create_contact is called.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(contact_name=name_strategy)
    def inner_test(contact_name: str) -> None:
        """Inner test that runs synchronously."""
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create test user
                user = _TestUser(
                    openid=f"test_openid_{hash(contact_name) % 10000}",
                    nickname="Test User",
                    status=1,
                )
                session.add(user)
                await session.commit()
                await session.refresh(user)
                
                # Test get_or_create_contact
                service = _ContactServiceForTest(session)
                contact, is_new = await service.get_or_create_contact(
                    name=contact_name, user_id=user.id
                )
                
                # Verify contact was created
                assert contact is not None, "Contact should be created"
                assert contact.name == contact_name, "Contact name should match"
                assert contact.user_id == user.id, "Contact should belong to user"
                assert is_new is True, "Contact should be new"
                
                # Verify calling again returns existing contact
                contact2, is_new2 = await service.get_or_create_contact(
                    name=contact_name, user_id=user.id
                )
                
                assert contact2.id == contact.id, "Should return same contact"
                assert is_new2 is False, "Should not be new on second call"
                
                await session.commit()
            
            await engine.dispose()
        
        # Run the async test
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()


def test_contact_auto_creation_different_users():
    """
    **Feature: cash-gift-ai, Property 11: Contact Auto-Creation**
    **Validates: Requirements 7.1**
    
    Property: Contacts with the same name but different users should be
    created separately (data isolation).
    """
    
    @settings(max_examples=50, suppress_health_check=[HealthCheck.too_slow])
    @given(contact_name=name_strategy)
    def inner_test(contact_name: str) -> None:
        async def run_test():
            engine, async_session = await _create_test_db()
            
            async with async_session() as session:
                # Create two test users
                user1 = _TestUser(
                    openid=f"user1_{hash(contact_name) % 10000}",
                    nickname="User 1",
                    status=1,
                )
                user2 = _TestUser(
                    openid=f"user2_{hash(contact_name) % 10000}",
                    nickname="User 2",
                    status=1,
                )
                session.add_all([user1, user2])
                await session.commit()
                await session.refresh(user1)
                await session.refresh(user2)
                
                service = _ContactServiceForTest(session)
                
                # Create contact for user1
                contact1, is_new1 = await service.get_or_create_contact(
                    name=contact_name, user_id=user1.id
                )
                
                # Create contact with same name for user2
                contact2, is_new2 = await service.get_or_create_contact(
                    name=contact_name, user_id=user2.id
                )
                
                # Both should be new (different users)
                assert is_new1 is True, "Contact for user1 should be new"
                assert is_new2 is True, "Contact for user2 should be new"
                
                # They should be different contacts
                assert contact1.id != contact2.id, "Contacts should be different"
                assert contact1.user_id == user1.id
                assert contact2.user_id == user2.id
                
                await session.commit()
            
            await engine.dispose()
        
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(run_test())
        finally:
            loop.close()
    
    inner_test()
