"""Property-based tests for JWT Token validity.

**Feature: cash-gift-ai, Property 1: JWT Token Validity**
**Validates: Requirements 1.4, 1.5**

This test verifies that for any valid user credentials, the User_Service SHALL
generate a JWT token that can be decoded to retrieve the original user_id,
and the token SHALL be rejected after expiration.
"""
from datetime import timedelta

from hypothesis import given, strategies as st, settings, HealthCheck

from app.core.security import (
    create_access_token,
    create_refresh_token,
    verify_access_token,
    verify_refresh_token,
    create_token_pair,
    TokenExpiredError,
    TokenInvalidError,
)


# Strategy for generating valid user IDs (positive integers)
user_id_strategy = st.integers(min_value=1, max_value=2**31 - 1)


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_access_token_roundtrip(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, creating an access token and verifying it
    SHALL return the original user_id.
    """
    # Create access token
    token = create_access_token(user_id)
    
    # Verify token returns original user_id
    decoded_user_id = verify_access_token(token)
    
    assert decoded_user_id == user_id


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_refresh_token_roundtrip(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, creating a refresh token and verifying it
    SHALL return the original user_id.
    """
    # Create refresh token
    token = create_refresh_token(user_id)
    
    # Verify token returns original user_id
    decoded_user_id = verify_refresh_token(token)
    
    assert decoded_user_id == user_id


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_token_pair_roundtrip(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, creating a token pair and verifying both
    tokens SHALL return the original user_id.
    """
    # Create token pair
    access_token, refresh_token = create_token_pair(user_id)
    
    # Verify both tokens return original user_id
    assert verify_access_token(access_token) == user_id
    assert verify_refresh_token(refresh_token) == user_id


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_expired_access_token_rejected(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, an access token created with negative
    expiration SHALL be rejected with TokenExpiredError.
    """
    # Create token that's already expired
    token = create_access_token(user_id, expires_delta=timedelta(seconds=-1))
    
    # Verify token is rejected
    try:
        verify_access_token(token)
        assert False, "Expected TokenExpiredError"
    except TokenExpiredError:
        pass  # Expected


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_expired_refresh_token_rejected(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, a refresh token created with negative
    expiration SHALL be rejected with TokenExpiredError.
    """
    # Create token that's already expired
    token = create_refresh_token(user_id, expires_delta=timedelta(seconds=-1))
    
    # Verify token is rejected
    try:
        verify_refresh_token(token)
        assert False, "Expected TokenExpiredError"
    except TokenExpiredError:
        pass  # Expected


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_access_token_rejected_as_refresh(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, an access token SHALL be rejected
    when verified as a refresh token.
    """
    # Create access token
    token = create_access_token(user_id)
    
    # Verify it's rejected as refresh token
    try:
        verify_refresh_token(token)
        assert False, "Expected TokenInvalidError"
    except TokenInvalidError:
        pass  # Expected


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(user_id=user_id_strategy)
def test_refresh_token_rejected_as_access(user_id: int) -> None:
    """
    **Feature: cash-gift-ai, Property 1: JWT Token Validity**
    **Validates: Requirements 1.4, 1.5**
    
    Property: For any valid user_id, a refresh token SHALL be rejected
    when verified as an access token.
    """
    # Create refresh token
    token = create_refresh_token(user_id)
    
    # Verify it's rejected as access token
    try:
        verify_access_token(token)
        assert False, "Expected TokenInvalidError"
    except TokenInvalidError:
        pass  # Expected
