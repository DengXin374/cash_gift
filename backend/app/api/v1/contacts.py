"""Contact API routes."""
from fastapi import APIRouter, HTTPException, status, Query
from typing import Optional

from app.core.deps import CurrentUser, DbSession
from app.schemas.contact import (
    CreateContactRequest,
    UpdateContactRequest,
    ContactResponse,
    ContactWithStats,
    ContactListResponse,
    MergeContactsRequest,
)
from app.services.contact_service import ContactService


router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.get("", response_model=ContactListResponse)
async def list_contacts(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    name: Optional[str] = Query(default=None, description="Filter by name"),
    relation_type: Optional[str] = Query(default=None, description="Filter by relation type"),
) -> ContactListResponse:
    """List contacts with pagination and filtering.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        page: Page number (1-indexed)
        page_size: Items per page
        name: Filter by name (partial match)
        relation_type: Filter by relation type
        
    Returns:
        ContactListResponse with paginated contacts and stats
    """
    service = ContactService(db)
    return await service.list_contacts(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        name=name,
        relation_type=relation_type,
    )


@router.post("", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(
    request: CreateContactRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ContactResponse:
    """Create a new contact.
    
    Args:
        request: Contact creation request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Newly created contact
        
    Raises:
        HTTPException: 400 if contact with same name already exists
    """
    service = ContactService(db)
    
    try:
        contact = await service.create_contact(current_user.id, request)
        return ContactResponse.model_validate(contact)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )



@router.get("/{contact_id}", response_model=ContactWithStats)
async def get_contact(
    contact_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> ContactWithStats:
    """Get a contact by ID with transaction statistics.
    
    Args:
        contact_id: Contact ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Contact with stats
        
    Raises:
        HTTPException: 404 if contact not found
    """
    service = ContactService(db)
    contact = await service.get_contact_with_stats(contact_id, current_user.id)
    
    if not contact:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with ID {contact_id} not found",
        )
    
    return contact


@router.put("/{contact_id}", response_model=ContactResponse)
async def update_contact(
    contact_id: int,
    request: UpdateContactRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ContactResponse:
    """Update an existing contact.
    
    Args:
        contact_id: Contact ID
        request: Contact update request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated contact
        
    Raises:
        HTTPException: 404 if contact not found
        HTTPException: 400 if updating name to one that already exists
    """
    service = ContactService(db)
    
    try:
        contact = await service.update_contact(contact_id, current_user.id, request)
        if not contact:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Contact with ID {contact_id} not found",
            )
        return ContactResponse.model_validate(contact)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.delete("/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(
    contact_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    """Delete a contact.
    
    Note: Related ledger records will have contact_id set to NULL.
    
    Args:
        contact_id: Contact ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: 404 if contact not found
    """
    service = ContactService(db)
    deleted = await service.delete_contact(contact_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Contact with ID {contact_id} not found",
        )


@router.post("/merge", response_model=ContactWithStats)
async def merge_contacts(
    request: MergeContactsRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ContactWithStats:
    """Merge multiple contacts into one.
    
    All ledger records from source contacts will be reassigned to the target contact.
    Source contacts will be deleted after merge.
    
    Args:
        request: Merge request with source_ids and target_id
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Target contact with updated stats
        
    Raises:
        HTTPException: 400 if target or source contacts not found
    """
    service = ContactService(db)
    
    try:
        target, records_updated = await service.merge_contacts(current_user.id, request)
        return await service.get_contact_with_stats(target.id, current_user.id)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
