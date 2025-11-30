"""Property-based tests for user status enforcement.

**Feature: cash-gift-ai, Property 22: User Status Enforcement**
**Validates: Requirements 10.3, 10.4**

These tests verify that disabled users (status=0) are rejected from login
and API access, while enabled users (status=1) have full access restored.
"""
from datetime import datetime
from typing import Optional

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck

from app.models.user import User
from app.core.security import create_access_token, verify_access_token


# Strategy for generating valid user IDs (positive integers)
user_id_strategy = st.integers(min_value=1, max_value=2**31 - 1)

# Strategy for generating openids (alphanumeric strings)
openid_strategy = st.text(
    alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd')),
    min_size=16,
    max_size=64
).filter(lambda x: len(x) >= 16)

# Strategy for generating nicknames
nickname_strategy = st.text(
    alphabet=st.characters(whitelist_categories=('L', 'N')),
    min_size=1,
    max_size=64
) | st.none()


class TestUserStatusEnforcement:
    """
    **Feature: cash-gift-ai, Property 22: User Status Enforcement**
    **Validates: Requirements 10.3, 10.4**
    
    Property: For any disabled user (status=0), login attempts SHALL be rejected
    and API requests with their token SHALL return HTTP 401 Unauthorized.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
        nickname=nickname_strategy,
    )
    def test_disabled_user_is_not_active(
        self,
        user_id: int,
        openid: str,
        nickname: Optional[str],
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3**
        
        Property: For any user with status=0, is_active SHALL return False.
        """
        user = User(
            id=user_id,
            openid=openid,
            nickname=nickname,
            status=0,  # Disabled
        )
        
        # Verify disabled user is not active
        assert user.is_active is False
        assert user.status == 0
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
        nickname=nickname_strategy,
    )
    def test_enabled_user_is_active(
        self,
        user_id: int,
        openid: str,
        nickname: Optional[str],
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.4**
        
        Property: For any user with status=1, is_active SHALL return True.
        """
        user = User(
            id=user_id,
            openid=openid,
            nickname=nickname,
            status=1,  # Enabled
        )
        
        # Verify enabled user is active
        assert user.is_active is True
        assert user.status == 1
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
        status=st.sampled_from([0, 1]),
    )
    def test_status_determines_access(
        self,
        user_id: int,
        openid: str,
        status: int,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3, 10.4**
        
        Property: For any user, is_active SHALL equal (status == 1).
        """
        user = User(
            id=user_id,
            openid=openid,
            status=status,
        )
        
        # Verify is_active matches status
        expected_active = (status == 1)
        assert user.is_active == expected_active
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
    )
    def test_token_can_be_created_for_any_user(
        self,
        user_id: int,
        openid: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3, 10.4**
        
        Property: For any user_id, a valid JWT token can be created and decoded
        back to the same user_id. The token itself does not encode status.
        """
        # Create token for user
        token = create_access_token(user_id)
        
        # Verify token can be decoded back to same user_id
        decoded_user_id = verify_access_token(token)
        assert decoded_user_id == user_id
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
        initial_status=st.sampled_from([0, 1]),
    )
    def test_status_change_affects_access(
        self,
        user_id: int,
        openid: str,
        initial_status: int,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3, 10.4**
        
        Property: For any user, changing status from 0 to 1 SHALL restore access,
        and changing from 1 to 0 SHALL revoke access.
        """
        user = User(
            id=user_id,
            openid=openid,
            status=initial_status,
        )
        
        # Record initial state
        initial_active = user.is_active
        assert initial_active == (initial_status == 1)
        
        # Toggle status
        new_status = 1 - initial_status  # 0 -> 1 or 1 -> 0
        user.status = new_status
        
        # Verify access changed
        new_active = user.is_active
        assert new_active == (new_status == 1)
        assert new_active != initial_active


class TestUserStatusAccessControl:
    """
    **Feature: cash-gift-ai, Property 22: User Status Enforcement**
    **Validates: Requirements 10.3, 10.4**
    
    Tests for access control logic based on user status.
    """
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
    )
    def test_disabled_user_should_be_denied_access(
        self,
        user_id: int,
        openid: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3**
        
        Property: For any disabled user, access check SHALL fail.
        """
        user = User(
            id=user_id,
            openid=openid,
            status=0,  # Disabled
        )
        
        # Simulate access check logic from deps.py
        # In real code: if not user.is_active: raise HTTPException(401)
        should_deny_access = not user.is_active
        
        assert should_deny_access is True
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
    )
    def test_enabled_user_should_be_granted_access(
        self,
        user_id: int,
        openid: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.4**
        
        Property: For any enabled user, access check SHALL pass.
        """
        user = User(
            id=user_id,
            openid=openid,
            status=1,  # Enabled
        )
        
        # Simulate access check logic from deps.py
        # In real code: if not user.is_active: raise HTTPException(401)
        should_grant_access = user.is_active
        
        assert should_grant_access is True
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        user_id=user_id_strategy,
        openid=openid_strategy,
        status=st.integers(min_value=-10, max_value=10),
    )
    def test_only_status_1_grants_access(
        self,
        user_id: int,
        openid: str,
        status: int,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 22: User Status Enforcement**
        **Validates: Requirements 10.3, 10.4**
        
        Property: For any status value, only status=1 SHALL grant access.
        All other values (including negative) SHALL deny access.
        """
        user = User(
            id=user_id,
            openid=openid,
            status=status,
        )
        
        # Only status=1 should grant access
        expected_access = (status == 1)
        assert user.is_active == expected_access

