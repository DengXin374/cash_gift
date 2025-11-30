"""Security utilities for JWT token management."""
from datetime import datetime, timedelta
from typing import Optional, Any

from jose import jwt, JWTError

from app.core.config import settings


class TokenError(Exception):
    """Exception raised for token-related errors."""
    pass


class TokenExpiredError(TokenError):
    """Exception raised when token has expired."""
    pass


class TokenInvalidError(TokenError):
    """Exception raised when token is invalid."""
    pass


def create_access_token(
    subject: int | str,
    expires_delta: Optional[timedelta] = None,
    additional_claims: Optional[dict[str, Any]] = None,
) -> str:
    """Create a JWT access token.
    
    Args:
        subject: Token subject (typically user_id)
        expires_delta: Optional custom expiration time
        additional_claims: Optional additional JWT claims
        
    Returns:
        Encoded JWT token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "access",
        "iat": datetime.utcnow(),
    }
    
    if additional_claims:
        to_encode.update(additional_claims)
    
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def create_refresh_token(
    subject: int | str,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a JWT refresh token.
    
    Args:
        subject: Token subject (typically user_id)
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT refresh token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    to_encode = {
        "sub": str(subject),
        "exp": expire,
        "type": "refresh",
        "iat": datetime.utcnow(),
    }
    
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def decode_token(token: str) -> dict[str, Any]:
    """Decode and validate a JWT token.
    
    Args:
        token: JWT token string
        
    Returns:
        Decoded token payload
        
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid
    """
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        return payload
    except jwt.ExpiredSignatureError:
        raise TokenExpiredError("Token has expired")
    except JWTError as e:
        raise TokenInvalidError(f"Invalid token: {str(e)}")


def verify_access_token(token: str) -> int:
    """Verify an access token and return the user_id.
    
    Args:
        token: JWT access token string
        
    Returns:
        User ID from token subject
        
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid or not an access token
    """
    payload = decode_token(token)
    
    if payload.get("type") != "access":
        raise TokenInvalidError("Invalid token type: expected access token")
    
    subject = payload.get("sub")
    if not subject:
        raise TokenInvalidError("Token missing subject")
    
    try:
        return int(subject)
    except ValueError:
        raise TokenInvalidError("Invalid token subject")


def verify_refresh_token(token: str) -> int:
    """Verify a refresh token and return the user_id.
    
    Args:
        token: JWT refresh token string
        
    Returns:
        User ID from token subject
        
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid or not a refresh token
    """
    payload = decode_token(token)
    
    if payload.get("type") != "refresh":
        raise TokenInvalidError("Invalid token type: expected refresh token")
    
    subject = payload.get("sub")
    if not subject:
        raise TokenInvalidError("Token missing subject")
    
    try:
        return int(subject)
    except ValueError:
        raise TokenInvalidError("Invalid token subject")


def create_token_pair(user_id: int) -> tuple[str, str]:
    """Create both access and refresh tokens for a user.
    
    Args:
        user_id: User ID to encode in tokens
        
    Returns:
        Tuple of (access_token, refresh_token)
    """
    access_token = create_access_token(user_id)
    refresh_token = create_refresh_token(user_id)
    return access_token, refresh_token


def create_admin_access_token(
    admin_id: int,
    role_name: Optional[str] = None,
    permissions: Optional[list[str]] = None,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a JWT access token for admin user.
    
    Args:
        admin_id: Admin user ID
        role_name: Admin's role name
        permissions: List of permission strings
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT token string
    """
    additional_claims = {
        "token_type": "admin",
        "role": role_name,
        "permissions": permissions or [],
    }
    return create_access_token(
        subject=admin_id,
        expires_delta=expires_delta,
        additional_claims=additional_claims,
    )


def create_admin_refresh_token(
    admin_id: int,
    expires_delta: Optional[timedelta] = None,
) -> str:
    """Create a JWT refresh token for admin user.
    
    Args:
        admin_id: Admin user ID
        expires_delta: Optional custom expiration time
        
    Returns:
        Encoded JWT refresh token string
    """
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(
            days=settings.REFRESH_TOKEN_EXPIRE_DAYS
        )
    
    to_encode = {
        "sub": str(admin_id),
        "exp": expire,
        "type": "refresh",
        "token_type": "admin",
        "iat": datetime.utcnow(),
    }
    
    return jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )


def verify_admin_access_token(token: str) -> dict[str, Any]:
    """Verify an admin access token and return the payload.
    
    Args:
        token: JWT access token string
        
    Returns:
        Dict containing admin_id, role, and permissions
        
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid or not an admin token
    """
    payload = decode_token(token)
    
    if payload.get("type") != "access":
        raise TokenInvalidError("Invalid token type: expected access token")
    
    if payload.get("token_type") != "admin":
        raise TokenInvalidError("Invalid token type: expected admin token")
    
    subject = payload.get("sub")
    if not subject:
        raise TokenInvalidError("Token missing subject")
    
    try:
        admin_id = int(subject)
    except ValueError:
        raise TokenInvalidError("Invalid token subject")
    
    return {
        "admin_id": admin_id,
        "role": payload.get("role"),
        "permissions": payload.get("permissions", []),
    }


def verify_admin_refresh_token(token: str) -> int:
    """Verify an admin refresh token and return the admin_id.
    
    Args:
        token: JWT refresh token string
        
    Returns:
        Admin user ID from token subject
        
    Raises:
        TokenExpiredError: If token has expired
        TokenInvalidError: If token is invalid or not an admin refresh token
    """
    payload = decode_token(token)
    
    if payload.get("type") != "refresh":
        raise TokenInvalidError("Invalid token type: expected refresh token")
    
    if payload.get("token_type") != "admin":
        raise TokenInvalidError("Invalid token type: expected admin token")
    
    subject = payload.get("sub")
    if not subject:
        raise TokenInvalidError("Token missing subject")
    
    try:
        return int(subject)
    except ValueError:
        raise TokenInvalidError("Invalid token subject")


def create_admin_token_pair(
    admin_id: int,
    role_name: Optional[str] = None,
    permissions: Optional[list[str]] = None,
) -> tuple[str, str]:
    """Create both access and refresh tokens for an admin user.
    
    Args:
        admin_id: Admin user ID to encode in tokens
        role_name: Admin's role name
        permissions: List of permission strings
        
    Returns:
        Tuple of (access_token, refresh_token)
    """
    access_token = create_admin_access_token(admin_id, role_name, permissions)
    refresh_token = create_admin_refresh_token(admin_id)
    return access_token, refresh_token
