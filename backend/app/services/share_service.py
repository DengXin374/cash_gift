"""Share service for family data sharing.

This service implements share invitation generation, acceptance, and revocation
with proper permission validation.
"""
import secrets
from datetime import datetime, timedelta
from typing import Optional, List, Tuple

from sqlalchemy import select, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.share_relation import ShareRelation, ShareInvite
from app.models.user import User
from app.schemas.share import (
    CreateInviteResponse,
    AcceptInviteResponse,
    ShareRelationResponse,
    ShareRelationListResponse,
)


# Constants
INVITE_CODE_LENGTH = 16
INVITE_EXPIRATION_HOURS = 24


class ShareServiceError(Exception):
    """Base exception for share service errors."""
    pass


class InviteCodeExpiredError(ShareServiceError):
    """Exception raised when invite code has expired."""
    pass


class InviteCodeInvalidError(ShareServiceError):
    """Exception raised when invite code is invalid."""
    pass


class InviteCodeAlreadyUsedError(ShareServiceError):
    """Exception raised when invite code has already been used."""
    pass


class AlreadySharedError(ShareServiceError):
    """Exception raised when share relation already exists."""
    pass


class SelfShareError(ShareServiceError):
    """Exception raised when user tries to share with themselves."""
    pass


class ShareRelationNotFoundError(ShareServiceError):
    """Exception raised when share relation is not found."""
    pass


class ShareService:
    """Service for handling share operations.
    
    Implements invitation code generation, acceptance, and revocation
    with proper permission validation.
    """
    
    def __init__(self, db: AsyncSession):
        """Initialize share service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
    
    def _generate_invite_code(self) -> str:
        """Generate a unique invitation code.
        
        Returns:
            A random alphanumeric string of INVITE_CODE_LENGTH characters
        """
        return secrets.token_urlsafe(INVITE_CODE_LENGTH)[:INVITE_CODE_LENGTH].upper()
    
    async def create_invite(self, sharer_id: int) -> CreateInviteResponse:
        """Create a new share invitation.
        
        Generates a unique invitation code valid for 24 hours.
        
        Args:
            sharer_id: ID of the user creating the invitation
            
        Returns:
            CreateInviteResponse with invite code and expiration
        """
        # Generate unique invite code
        invite_code = self._generate_invite_code()
        
        # Ensure uniqueness (regenerate if collision)
        while await self._invite_code_exists(invite_code):
            invite_code = self._generate_invite_code()
        
        # Calculate expiration time
        expires_at = datetime.utcnow() + timedelta(hours=INVITE_EXPIRATION_HOURS)
        
        # Create invite record
        invite = ShareInvite(
            sharer_id=sharer_id,
            invite_code=invite_code,
            expires_at=expires_at,
        )
        
        self.db.add(invite)
        await self.db.flush()
        
        return CreateInviteResponse(
            invite_code=invite_code,
            expires_at=expires_at,
        )
    
    async def _invite_code_exists(self, invite_code: str) -> bool:
        """Check if an invite code already exists.
        
        Args:
            invite_code: The invite code to check
            
        Returns:
            True if code exists, False otherwise
        """
        result = await self.db.execute(
            select(ShareInvite).where(ShareInvite.invite_code == invite_code)
        )
        return result.scalar_one_or_none() is not None
    
    async def get_invite_by_code(self, invite_code: str) -> Optional[ShareInvite]:
        """Get an invitation by its code.
        
        Args:
            invite_code: The invitation code
            
        Returns:
            ShareInvite if found, None otherwise
        """
        result = await self.db.execute(
            select(ShareInvite).where(ShareInvite.invite_code == invite_code)
        )
        return result.scalar_one_or_none()
    
    async def accept_invite(
        self, invite_code: str, viewer_id: int
    ) -> AcceptInviteResponse:
        """Accept a share invitation.
        
        Validates the invitation code and creates a share relation.
        
        Args:
            invite_code: The invitation code
            viewer_id: ID of the user accepting the invitation
            
        Returns:
            AcceptInviteResponse with result details
            
        Raises:
            InviteCodeInvalidError: If code doesn't exist
            InviteCodeExpiredError: If code has expired
            InviteCodeAlreadyUsedError: If code has already been used
            SelfShareError: If user tries to accept their own invite
            AlreadySharedError: If share relation already exists
        """
        # Get the invite
        invite = await self.get_invite_by_code(invite_code)
        
        if not invite:
            raise InviteCodeInvalidError("Invalid invitation code")
        
        # Check if expired
        if invite.is_expired:
            raise InviteCodeExpiredError("Invitation code has expired")
        
        # Check if already used
        if invite.is_used:
            raise InviteCodeAlreadyUsedError("Invitation code has already been used")
        
        # Check if user is trying to accept their own invite
        if invite.sharer_id == viewer_id:
            raise SelfShareError("Cannot accept your own invitation")
        
        # Check if share relation already exists
        existing = await self.get_share_relation(invite.sharer_id, viewer_id)
        if existing:
            raise AlreadySharedError("Share relation already exists")
        
        # Create share relation
        relation = ShareRelation(
            sharer_id=invite.sharer_id,
            viewer_id=viewer_id,
        )
        self.db.add(relation)
        
        # Mark invite as used
        invite.used_at = datetime.utcnow()
        invite.used_by = viewer_id
        
        await self.db.flush()
        
        # Get sharer info
        sharer = await self._get_user_by_id(invite.sharer_id)
        
        return AcceptInviteResponse(
            success=True,
            message="Successfully joined family sharing",
            sharer_id=invite.sharer_id,
            sharer_nickname=sharer.nickname if sharer else None,
        )
    
    async def get_share_relation(
        self, sharer_id: int, viewer_id: int
    ) -> Optional[ShareRelation]:
        """Get a share relation between two users.
        
        Args:
            sharer_id: ID of the data owner
            viewer_id: ID of the viewer
            
        Returns:
            ShareRelation if exists, None otherwise
        """
        result = await self.db.execute(
            select(ShareRelation).where(
                and_(
                    ShareRelation.sharer_id == sharer_id,
                    ShareRelation.viewer_id == viewer_id,
                )
            )
        )
        return result.scalar_one_or_none()
    
    async def get_share_relation_by_id(
        self, relation_id: int
    ) -> Optional[ShareRelation]:
        """Get a share relation by ID.
        
        Args:
            relation_id: ID of the share relation
            
        Returns:
            ShareRelation if found, None otherwise
        """
        result = await self.db.execute(
            select(ShareRelation).where(ShareRelation.id == relation_id)
        )
        return result.scalar_one_or_none()
    
    async def list_share_relations(
        self, user_id: int
    ) -> ShareRelationListResponse:
        """List all share relations for a user.
        
        Returns both relations where user is sharer and where user is viewer.
        
        Args:
            user_id: ID of the current user
            
        Returns:
            ShareRelationListResponse with all relations
        """
        # Get all relations where user is sharer or viewer
        result = await self.db.execute(
            select(ShareRelation).where(
                or_(
                    ShareRelation.sharer_id == user_id,
                    ShareRelation.viewer_id == user_id,
                )
            )
        )
        relations = result.scalars().all()
        
        # Build response items with user info
        items = []
        for relation in relations:
            sharer = await self._get_user_by_id(relation.sharer_id)
            viewer = await self._get_user_by_id(relation.viewer_id)
            
            items.append(ShareRelationResponse(
                id=relation.id,
                sharer_id=relation.sharer_id,
                sharer_nickname=sharer.nickname if sharer else None,
                viewer_id=relation.viewer_id,
                viewer_nickname=viewer.nickname if viewer else None,
                is_owner=(relation.sharer_id == user_id),
                created_at=relation.created_at,
            ))
        
        return ShareRelationListResponse(
            items=items,
            total=len(items),
        )
    
    async def revoke_share(
        self, relation_id: int, user_id: int
    ) -> bool:
        """Revoke a share relation.
        
        Only the sharer (data owner) can revoke a share relation.
        
        Args:
            relation_id: ID of the share relation to revoke
            user_id: ID of the user requesting revocation
            
        Returns:
            True if revoked successfully
            
        Raises:
            ShareRelationNotFoundError: If relation doesn't exist
            PermissionError: If user is not the sharer
        """
        relation = await self.get_share_relation_by_id(relation_id)
        
        if not relation:
            raise ShareRelationNotFoundError("Share relation not found")
        
        # Only sharer can revoke
        if relation.sharer_id != user_id:
            raise PermissionError("Only the data owner can revoke sharing")
        
        await self.db.delete(relation)
        await self.db.flush()
        
        return True
    
    async def can_view_user_data(
        self, viewer_id: int, target_user_id: int
    ) -> bool:
        """Check if a user can view another user's data.
        
        A user can view data if:
        1. They are the owner (viewer_id == target_user_id)
        2. They have an active share relation as viewer
        
        Args:
            viewer_id: ID of the user trying to view
            target_user_id: ID of the user whose data is being accessed
            
        Returns:
            True if access is allowed, False otherwise
        """
        # Owner can always view their own data
        if viewer_id == target_user_id:
            return True
        
        # Check for share relation
        relation = await self.get_share_relation(target_user_id, viewer_id)
        return relation is not None
    
    async def get_shared_users(self, viewer_id: int) -> List[User]:
        """Get list of users who have shared their data with the viewer.
        
        Args:
            viewer_id: ID of the viewer
            
        Returns:
            List of User objects who have shared with this viewer
        """
        result = await self.db.execute(
            select(ShareRelation).where(ShareRelation.viewer_id == viewer_id)
        )
        relations = result.scalars().all()
        
        users = []
        for relation in relations:
            user = await self._get_user_by_id(relation.sharer_id)
            if user:
                users.append(user)
        
        return users
    
    async def _get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get a user by ID.
        
        Args:
            user_id: User ID
            
        Returns:
            User if found, None otherwise
        """
        result = await self.db.execute(
            select(User).where(User.id == user_id)
        )
        return result.scalar_one_or_none()
    
    async def verify_shared_access(
        self, viewer_id: int, target_user_id: int
    ) -> Tuple[bool, bool]:
        """Verify if a user has access to another user's data and determine access type.
        
        Args:
            viewer_id: ID of the user trying to access
            target_user_id: ID of the user whose data is being accessed
            
        Returns:
            Tuple of (has_access, is_read_only)
            - has_access: True if user can access the data
            - is_read_only: True if access is read-only (viewer), False if owner
        """
        # Owner has full access
        if viewer_id == target_user_id:
            return (True, False)
        
        # Check for share relation
        relation = await self.get_share_relation(target_user_id, viewer_id)
        if relation:
            return (True, True)  # Viewer has read-only access
        
        return (False, False)  # No access
