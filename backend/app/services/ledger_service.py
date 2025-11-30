"""Ledger service for managing gift money records.

This service implements CRUD operations for ledger records with data isolation
ensuring users can only access their own records.
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Optional, List, Tuple

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ledger_record import LedgerRecord
from app.models.contact import Contact
from app.schemas.ledger import (
    CreateRecordRequest,
    UpdateRecordRequest,
    LedgerRecordResponse,
    RecordListResponse,
)
from app.services.contact_service import ContactService


class LedgerService:
    """Service for handling ledger record operations.
    
    All operations enforce data isolation by filtering on user_id.
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize ledger service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
        self.contact_service = ContactService(db)
    
    async def get_record_by_id(
        self, record_id: int, user_id: int
    ) -> Optional[LedgerRecord]:
        """Get a ledger record by ID for a specific user.
        
        Implements data isolation by requiring user_id match.
        
        Args:
            record_id: Record ID
            user_id: User ID (for data isolation)
            
        Returns:
            LedgerRecord if found and belongs to user, None otherwise
        """
        result = await self.db.execute(
            select(LedgerRecord).where(
                and_(
                    LedgerRecord.id == record_id,
                    LedgerRecord.user_id == user_id
                )
            )
        )
        return result.scalar_one_or_none()

    async def create_record(
        self, user_id: int, request: CreateRecordRequest
    ) -> LedgerRecord:
        """Create a new ledger record.
        
        If contact_id is not provided but contact_name is, the service will
        automatically create or find the contact.
        
        Args:
            user_id: User ID
            request: Record creation request
            
        Returns:
            Newly created LedgerRecord
        """
        # Get or create contact if contact_id not provided
        contact_id = request.contact_id
        if contact_id is None:
            contact, _ = await self.contact_service.get_or_create_contact(
                request.contact_name, user_id
            )
            contact_id = contact.id
        
        # Create the ledger record
        record = LedgerRecord(
            user_id=user_id,
            contact_id=contact_id,
            direction=request.direction,
            amount=request.amount,
            event_type=request.event_type,
            event_date=request.event_date,
            channel=request.channel,
            remark=request.remark,
        )
        
        self.db.add(record)
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def update_record(
        self, record_id: int, user_id: int, request: UpdateRecordRequest
    ) -> Optional[LedgerRecord]:
        """Update an existing ledger record.
        
        Implements data isolation by requiring user_id match.
        Updates the updated_at timestamp for audit trail.
        
        Args:
            record_id: Record ID
            user_id: User ID (for data isolation)
            request: Record update request
            
        Returns:
            Updated LedgerRecord if found, None otherwise
        """
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return None
        
        # Update contact if contact_name is provided
        if request.contact_name is not None:
            if request.contact_id is not None:
                record.contact_id = request.contact_id
            else:
                contact, _ = await self.contact_service.get_or_create_contact(
                    request.contact_name, user_id
                )
                record.contact_id = contact.id
        elif request.contact_id is not None:
            record.contact_id = request.contact_id
        
        # Update other fields if provided
        if request.direction is not None:
            record.direction = request.direction
        if request.amount is not None:
            record.amount = request.amount
        if request.event_type is not None:
            record.event_type = request.event_type
        if request.event_date is not None:
            record.event_date = request.event_date
        if request.remark is not None:
            record.remark = request.remark
        
        # updated_at is automatically updated by SQLAlchemy onupdate
        await self.db.flush()
        await self.db.refresh(record)
        return record
    
    async def delete_record(
        self, record_id: int, user_id: int
    ) -> bool:
        """Delete a ledger record.
        
        Implements data isolation by requiring user_id match.
        
        Args:
            record_id: Record ID
            user_id: User ID (for data isolation)
            
        Returns:
            True if deleted, False if not found
        """
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return False
        
        await self.db.delete(record)
        await self.db.flush()
        return True

    async def list_records(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        direction: Optional[int] = None,
        event_type: Optional[str] = None,
        contact_name: Optional[str] = None,
        start_date: Optional[date] = None,
        end_date: Optional[date] = None,
    ) -> RecordListResponse:
        """List ledger records with pagination and filtering.
        
        Records are returned in reverse chronological order (newest first).
        Implements data isolation by filtering on user_id.
        
        Args:
            user_id: User ID (for data isolation)
            page: Page number (1-indexed)
            page_size: Items per page
            direction: Filter by direction (1=income, -1=expense)
            event_type: Filter by event type
            contact_name: Filter by contact name (partial match)
            start_date: Filter by start date (inclusive)
            end_date: Filter by end date (inclusive)
            
        Returns:
            RecordListResponse with paginated records
        """
        # Build base query with user_id filter (data isolation)
        query = select(LedgerRecord).where(LedgerRecord.user_id == user_id)
        
        # Apply filters
        if direction is not None:
            query = query.where(LedgerRecord.direction == direction)
        if event_type is not None:
            query = query.where(LedgerRecord.event_type == event_type)
        if start_date is not None:
            query = query.where(LedgerRecord.event_date >= start_date)
        if end_date is not None:
            query = query.where(LedgerRecord.event_date <= end_date)
        
        # Filter by contact name (requires join)
        if contact_name is not None:
            query = query.join(
                Contact, LedgerRecord.contact_id == Contact.id
            ).where(Contact.name.ilike(f"%{contact_name}%"))
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply ordering (reverse chronological - newest first)
        query = query.order_by(desc(LedgerRecord.event_date), desc(LedgerRecord.id))
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)
        
        # Execute query
        result = await self.db.execute(query)
        records = result.scalars().all()
        
        # Build response items with contact names
        items = []
        for record in records:
            contact_name_value = ""
            if record.contact_id:
                contact = await self.contact_service.get_contact_by_id(
                    record.contact_id, user_id
                )
                if contact:
                    contact_name_value = contact.name
            
            items.append(LedgerRecordResponse(
                id=record.id,
                user_id=record.user_id,
                contact_id=record.contact_id,
                contact_name=contact_name_value,
                direction=record.direction,
                amount=record.amount,
                event_type=record.event_type,
                event_date=record.event_date,
                channel=record.channel,
                remark=record.remark,
                created_at=record.created_at,
                updated_at=record.updated_at,
            ))
        
        pages = (total + page_size - 1) // page_size if total > 0 else 1
        
        return RecordListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )
    
    async def get_record_with_contact_name(
        self, record_id: int, user_id: int
    ) -> Optional[LedgerRecordResponse]:
        """Get a ledger record with contact name.
        
        Args:
            record_id: Record ID
            user_id: User ID (for data isolation)
            
        Returns:
            LedgerRecordResponse if found, None otherwise
        """
        record = await self.get_record_by_id(record_id, user_id)
        if not record:
            return None
        
        contact_name = ""
        if record.contact_id:
            contact = await self.contact_service.get_contact_by_id(
                record.contact_id, user_id
            )
            if contact:
                contact_name = contact.name
        
        return LedgerRecordResponse(
            id=record.id,
            user_id=record.user_id,
            contact_id=record.contact_id,
            contact_name=contact_name,
            direction=record.direction,
            amount=record.amount,
            event_type=record.event_type,
            event_date=record.event_date,
            channel=record.channel,
            remark=record.remark,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )
