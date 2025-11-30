"""Contact service for managing user contacts."""
from decimal import Decimal
from typing import Optional, List, Tuple

from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.contact import Contact
from app.models.ledger_record import LedgerRecord
from app.schemas.contact import (
    CreateContactRequest,
    UpdateContactRequest,
    ContactWithStats,
    ContactListResponse,
    MergeContactsRequest,
)


class ContactService:
    """Service for handling contact operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize contact service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    async def get_contact_by_id(
        self, contact_id: int, user_id: int
    ) -> Optional[Contact]:
        """Get a contact by ID for a specific user.
        
        Args:
            contact_id: Contact ID
            user_id: User ID (for data isolation)
            
        Returns:
            Contact if found and belongs to user, None otherwise
        """
        result = await self.db.execute(
            select(Contact).where(
                and_(Contact.id == contact_id, Contact.user_id == user_id)
            )
        )
        return result.scalar_one_or_none()
    
    async def get_contact_by_name(
        self, name: str, user_id: int
    ) -> Optional[Contact]:
        """Get a contact by name for a specific user.
        
        Args:
            name: Contact name
            user_id: User ID (for data isolation)
            
        Returns:
            Contact if found, None otherwise
        """
        result = await self.db.execute(
            select(Contact).where(
                and_(Contact.name == name, Contact.user_id == user_id)
            )
        )
        return result.scalar_one_or_none()

    
    async def get_or_create_contact(
        self, name: str, user_id: int
    ) -> Tuple[Contact, bool]:
        """Get existing contact or create a new one.
        
        This implements the auto-creation logic for contacts.
        When a new name appears in a gift record, a contact is automatically created.
        
        Args:
            name: Contact name
            user_id: User ID
            
        Returns:
            Tuple of (Contact, is_new) where is_new indicates if contact was created
        """
        contact = await self.get_contact_by_name(name, user_id)
        if contact:
            return contact, False
        
        # Create new contact
        contact = Contact(
            user_id=user_id,
            name=name,
        )
        self.db.add(contact)
        await self.db.flush()
        await self.db.refresh(contact)
        return contact, True
    
    async def create_contact(
        self, user_id: int, request: CreateContactRequest
    ) -> Contact:
        """Create a new contact.
        
        Args:
            user_id: User ID
            request: Contact creation request
            
        Returns:
            Newly created Contact
            
        Raises:
            ValueError: If contact with same name already exists
        """
        # Check for duplicate name
        existing = await self.get_contact_by_name(request.name, user_id)
        if existing:
            raise ValueError(f"Contact with name '{request.name}' already exists")
        
        contact = Contact(
            user_id=user_id,
            name=request.name,
            relation_type=request.relation_type,
            phone=request.phone,
            note=request.note,
        )
        self.db.add(contact)
        await self.db.flush()
        await self.db.refresh(contact)
        return contact
    
    async def update_contact(
        self, contact_id: int, user_id: int, request: UpdateContactRequest
    ) -> Optional[Contact]:
        """Update an existing contact.
        
        Args:
            contact_id: Contact ID
            user_id: User ID (for data isolation)
            request: Contact update request
            
        Returns:
            Updated Contact if found, None otherwise
            
        Raises:
            ValueError: If updating name to one that already exists
        """
        contact = await self.get_contact_by_id(contact_id, user_id)
        if not contact:
            return None
        
        # Check for duplicate name if name is being changed
        if request.name and request.name != contact.name:
            existing = await self.get_contact_by_name(request.name, user_id)
            if existing:
                raise ValueError(f"Contact with name '{request.name}' already exists")
            contact.name = request.name
        
        if request.relation_type is not None:
            contact.relation_type = request.relation_type
        if request.phone is not None:
            contact.phone = request.phone
        if request.note is not None:
            contact.note = request.note
        
        await self.db.flush()
        await self.db.refresh(contact)
        return contact
    
    async def delete_contact(
        self, contact_id: int, user_id: int
    ) -> bool:
        """Delete a contact.
        
        Note: Related ledger records will have contact_id set to NULL
        due to ON DELETE SET NULL constraint.
        
        Args:
            contact_id: Contact ID
            user_id: User ID (for data isolation)
            
        Returns:
            True if deleted, False if not found
        """
        contact = await self.get_contact_by_id(contact_id, user_id)
        if not contact:
            return False
        
        await self.db.delete(contact)
        await self.db.flush()
        return True

    
    async def _get_contact_stats(
        self, contact_id: int, user_id: int
    ) -> dict:
        """Get transaction statistics for a contact.
        
        Args:
            contact_id: Contact ID
            user_id: User ID
            
        Returns:
            Dict with total_income, total_expense, net_balance, record_count
        """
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
            "total_income": total_income,
            "total_expense": total_expense,
            "net_balance": total_income - total_expense,
            "record_count": record_count,
        }
    
    async def get_contact_with_stats(
        self, contact_id: int, user_id: int
    ) -> Optional[ContactWithStats]:
        """Get a contact with transaction statistics.
        
        Args:
            contact_id: Contact ID
            user_id: User ID
            
        Returns:
            ContactWithStats if found, None otherwise
        """
        contact = await self.get_contact_by_id(contact_id, user_id)
        if not contact:
            return None
        
        stats = await self._get_contact_stats(contact_id, user_id)
        
        return ContactWithStats(
            id=contact.id,
            user_id=contact.user_id,
            name=contact.name,
            relation_type=contact.relation_type,
            phone=contact.phone,
            note=contact.note,
            created_at=contact.created_at,
            updated_at=contact.updated_at,
            **stats,
        )
    
    async def list_contacts(
        self,
        user_id: int,
        page: int = 1,
        page_size: int = 20,
        name: Optional[str] = None,
        relation_type: Optional[str] = None,
    ) -> ContactListResponse:
        """List contacts with pagination and filtering.
        
        Args:
            user_id: User ID
            page: Page number (1-indexed)
            page_size: Items per page
            name: Filter by name (partial match)
            relation_type: Filter by relation type
            
        Returns:
            ContactListResponse with paginated contacts and stats
        """
        # Build base query
        query = select(Contact).where(Contact.user_id == user_id)
        
        # Apply filters
        if name:
            query = query.where(Contact.name.ilike(f"%{name}%"))
        if relation_type:
            query = query.where(Contact.relation_type == relation_type)
        
        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0
        
        # Apply pagination
        offset = (page - 1) * page_size
        query = query.order_by(Contact.name).offset(offset).limit(page_size)
        
        # Execute query
        result = await self.db.execute(query)
        contacts = result.scalars().all()
        
        # Get stats for each contact
        items = []
        for contact in contacts:
            stats = await self._get_contact_stats(contact.id, user_id)
            items.append(ContactWithStats(
                id=contact.id,
                user_id=contact.user_id,
                name=contact.name,
                relation_type=contact.relation_type,
                phone=contact.phone,
                note=contact.note,
                created_at=contact.created_at,
                updated_at=contact.updated_at,
                **stats,
            ))
        
        pages = (total + page_size - 1) // page_size if total > 0 else 1
        
        return ContactListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            pages=pages,
        )

    
    async def merge_contacts(
        self, user_id: int, request: MergeContactsRequest
    ) -> Tuple[Contact, int]:
        """Merge multiple contacts into one.
        
        All ledger records from source contacts will be reassigned to the target contact.
        Source contacts will be deleted after merge.
        
        Args:
            user_id: User ID
            request: Merge request with source_ids and target_id
            
        Returns:
            Tuple of (target Contact, number of records updated)
            
        Raises:
            ValueError: If target contact not found or source contacts invalid
        """
        # Validate target contact exists and belongs to user
        target = await self.get_contact_by_id(request.target_id, user_id)
        if not target:
            raise ValueError(f"Target contact with ID {request.target_id} not found")
        
        # Ensure target is not in source list
        if request.target_id in request.source_ids:
            raise ValueError("Target contact cannot be in source contacts list")
        
        # Validate all source contacts exist and belong to user
        source_contacts = []
        for source_id in request.source_ids:
            source = await self.get_contact_by_id(source_id, user_id)
            if not source:
                raise ValueError(f"Source contact with ID {source_id} not found")
            source_contacts.append(source)
        
        # Update all ledger records from source contacts to target contact
        records_updated = 0
        for source in source_contacts:
            # Get all records for this source contact
            result = await self.db.execute(
                select(LedgerRecord).where(
                    and_(
                        LedgerRecord.contact_id == source.id,
                        LedgerRecord.user_id == user_id,
                    )
                )
            )
            records = result.scalars().all()
            
            # Update each record to point to target contact
            for record in records:
                record.contact_id = target.id
                records_updated += 1
            
            # Delete the source contact
            await self.db.delete(source)
        
        await self.db.flush()
        await self.db.refresh(target)
        
        return target, records_updated
    
    async def get_contacts_by_ids(
        self, contact_ids: List[int], user_id: int
    ) -> List[Contact]:
        """Get multiple contacts by IDs.
        
        Args:
            contact_ids: List of contact IDs
            user_id: User ID (for data isolation)
            
        Returns:
            List of contacts found
        """
        if not contact_ids:
            return []
        
        result = await self.db.execute(
            select(Contact).where(
                and_(
                    Contact.id.in_(contact_ids),
                    Contact.user_id == user_id,
                )
            )
        )
        return list(result.scalars().all())
