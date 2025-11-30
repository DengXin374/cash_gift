"""Ledger record API routes.

Implements CRUD operations for gift money records with data isolation.
"""
from datetime import date
from typing import Optional

from fastapi import APIRouter, HTTPException, status, Query

from app.core.deps import CurrentUser, DbSession
from app.schemas.ledger import (
    CreateRecordRequest,
    UpdateRecordRequest,
    LedgerRecordResponse,
    RecordListResponse,
)
from app.services.ledger_service import LedgerService


router = APIRouter(prefix="/ledger", tags=["ledger"])


@router.get("/records", response_model=RecordListResponse)
async def list_records(
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1, description="Page number"),
    page_size: int = Query(default=20, ge=1, le=100, description="Items per page"),
    direction: Optional[int] = Query(default=None, description="Filter by direction (1=income, -1=expense)"),
    event_type: Optional[str] = Query(default=None, description="Filter by event type"),
    contact_name: Optional[str] = Query(default=None, description="Filter by contact name"),
    start_date: Optional[date] = Query(default=None, description="Filter by start date"),
    end_date: Optional[date] = Query(default=None, description="Filter by end date"),
) -> RecordListResponse:
    """List ledger records with pagination and filtering.
    
    Records are returned in reverse chronological order (newest first).
    All records are filtered by the authenticated user's ID for data isolation.
    
    Args:
        current_user: Current authenticated user
        db: Database session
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
    service = LedgerService(db)
    return await service.list_records(
        user_id=current_user.id,
        page=page,
        page_size=page_size,
        direction=direction,
        event_type=event_type,
        contact_name=contact_name,
        start_date=start_date,
        end_date=end_date,
    )


@router.post("/records", response_model=LedgerRecordResponse, status_code=status.HTTP_201_CREATED)
async def create_record(
    request: CreateRecordRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> LedgerRecordResponse:
    """Create a new ledger record.
    
    If contact_id is not provided, a contact will be automatically created
    or found based on the contact_name.
    
    Args:
        request: Record creation request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Newly created record
    """
    service = LedgerService(db)
    record = await service.create_record(current_user.id, request)
    
    # Get the response with contact name
    response = await service.get_record_with_contact_name(record.id, current_user.id)
    if not response:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve created record",
        )
    
    return response


@router.get("/records/{record_id}", response_model=LedgerRecordResponse)
async def get_record(
    record_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> LedgerRecordResponse:
    """Get a ledger record by ID.
    
    Only returns records belonging to the authenticated user.
    
    Args:
        record_id: Record ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Ledger record
        
    Raises:
        HTTPException: 404 if record not found
    """
    service = LedgerService(db)
    response = await service.get_record_with_contact_name(record_id, current_user.id)
    
    if not response:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with ID {record_id} not found",
        )
    
    return response


@router.put("/records/{record_id}", response_model=LedgerRecordResponse)
async def update_record(
    record_id: int,
    request: UpdateRecordRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> LedgerRecordResponse:
    """Update an existing ledger record.
    
    Only updates records belonging to the authenticated user.
    Updates the updated_at timestamp for audit trail.
    
    Args:
        record_id: Record ID
        request: Record update request
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Updated record
        
    Raises:
        HTTPException: 404 if record not found
    """
    service = LedgerService(db)
    record = await service.update_record(record_id, current_user.id, request)
    
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with ID {record_id} not found",
        )
    
    # Get the response with contact name
    response = await service.get_record_with_contact_name(record.id, current_user.id)
    if not response:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve updated record",
        )
    
    return response


@router.delete("/records/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_record(
    record_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> None:
    """Delete a ledger record.
    
    Only deletes records belonging to the authenticated user.
    
    Args:
        record_id: Record ID
        current_user: Current authenticated user
        db: Database session
        
    Raises:
        HTTPException: 404 if record not found
    """
    service = LedgerService(db)
    deleted = await service.delete_record(record_id, current_user.id)
    
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Record with ID {record_id} not found",
        )
