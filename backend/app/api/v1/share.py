"""Share API routes for family data sharing.

Implements endpoints for:
- Creating share invitations
- Accepting share invitations
- Listing share relations
- Revoking share relations
- Viewing shared data
"""
from typing import Optional
from datetime import date

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.core.deps import CurrentUser, CurrentUserId, DbSession
from app.services.share_service import (
    ShareService,
    InviteCodeExpiredError,
    InviteCodeInvalidError,
    InviteCodeAlreadyUsedError,
    AlreadySharedError,
    SelfShareError,
    ShareRelationNotFoundError,
)
from app.services.ledger_service import LedgerService
from app.schemas.share import (
    CreateInviteResponse,
    AcceptInviteRequest,
    AcceptInviteResponse,
    ShareRelationListResponse,
    RevokeShareRequest,
)
from app.schemas.ledger import RecordListResponse


router = APIRouter(prefix="/share", tags=["share"])


@router.post("/invite", response_model=CreateInviteResponse)
async def create_invite(
    current_user: CurrentUser,
    db: DbSession,
) -> CreateInviteResponse:
    """Create a share invitation.
    
    Generates a unique invitation code valid for 24 hours.
    
    Requirements: 15.1
    """
    share_service = ShareService(db)
    result = await share_service.create_invite(current_user.id)
    await db.commit()
    return result


@router.post("/accept", response_model=AcceptInviteResponse)
async def accept_invite(
    request: AcceptInviteRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> AcceptInviteResponse:
    """Accept a share invitation.
    
    Validates the invitation code and creates a share relation.
    
    Requirements: 15.2
    """
    share_service = ShareService(db)
    
    try:
        result = await share_service.accept_invite(
            request.invite_code, current_user.id
        )
        await db.commit()
        return result
    except InviteCodeInvalidError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid invitation code",
        )
    except InviteCodeExpiredError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invitation code has expired",
        )
    except InviteCodeAlreadyUsedError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invitation code has already been used",
        )
    except SelfShareError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot accept your own invitation",
        )
    except AlreadySharedError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Share relation already exists",
        )


@router.get("/relations", response_model=ShareRelationListResponse)
async def list_relations(
    current_user: CurrentUser,
    db: DbSession,
) -> ShareRelationListResponse:
    """List all share relations for the current user.
    
    Returns both relations where user is sharer and where user is viewer.
    
    Requirements: 15.3
    """
    share_service = ShareService(db)
    return await share_service.list_share_relations(current_user.id)


@router.delete("/relations/{relation_id}")
async def revoke_share(
    relation_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> dict:
    """Revoke a share relation.
    
    Only the sharer (data owner) can revoke a share relation.
    Access is revoked immediately.
    
    Requirements: 15.5
    """
    share_service = ShareService(db)
    
    try:
        await share_service.revoke_share(relation_id, current_user.id)
        await db.commit()
        return {"success": True, "message": "Share relation revoked successfully"}
    except ShareRelationNotFoundError:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Share relation not found",
        )
    except PermissionError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only the data owner can revoke sharing",
        )


@router.get("/shared-data/{sharer_id}/records", response_model=RecordListResponse)
async def get_shared_records(
    sharer_id: int,
    current_user: CurrentUser,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    direction: Optional[int] = Query(default=None),
    event_type: Optional[str] = Query(default=None),
    contact_name: Optional[str] = Query(default=None),
    start_date: Optional[date] = Query(default=None),
    end_date: Optional[date] = Query(default=None),
) -> RecordListResponse:
    """Get ledger records from a shared user.
    
    This endpoint allows viewing another user's records if a share relation exists.
    The data is read-only.
    
    Requirements: 15.3, 15.4, 15.6, 15.7
    """
    share_service = ShareService(db)
    
    # Verify access permission
    has_access, is_read_only = await share_service.verify_shared_access(
        current_user.id, sharer_id
    )
    
    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this user's data",
        )
    
    # Get records (read-only access)
    ledger_service = LedgerService(db)
    return await ledger_service.list_records(
        user_id=sharer_id,
        page=page,
        page_size=page_size,
        direction=direction,
        event_type=event_type,
        contact_name=contact_name,
        start_date=start_date,
        end_date=end_date,
    )
