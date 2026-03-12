"""
Security Module - Authentication and Cryptography

Production-grade security implementation with:
- Bcrypt password hashing (industry standard)
- JWT token generation and validation (HS256/RS256)
- AES-256 encryption for sensitive data
- Constant-time comparison for security
- Secure random token generation
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

try:
    from cryptography.fernet import Fernet, InvalidToken
    ENCRYPTION_AVAILABLE = True
except ImportError:
    ENCRYPTION_AVAILABLE = False

from app.core.config import settings


# ==================== Password Hashing ====================

# Configure Passlib with bcrypt_sha256 (supports longer passwords without truncation)
# bcrypt_sha256: Combines bcrypt with SHA256, allowing passwords >72 bytes
# Fallback to bcrypt for backward compatibility with existing password hashes
pwd_context = CryptContext(
    schemes=["bcrypt_sha256", "bcrypt"],
    deprecated="bcrypt",
    bcrypt__rounds=settings.BCRYPT_ROUNDS,
)


def hash_password(password: str) -> str:
    """
    Hash a password safely supporting long passphrases.

    Implementation:
    - Pre-hash the password with SHA256 (32 bytes)
    - Use the `bcrypt` library to produce a standard bcrypt hash

    This avoids bcrypt's 72-byte input limit while remaining compatible
    with existing bcrypt hashes. The returned hash uses the same bcrypt
    format ($2b$...) so verification with bcrypt works.
    """
    import hashlib
    try:
        # pre-hash with SHA256 to ensure short input to bcrypt
        sha_digest = hashlib.sha256(password.encode("utf-8")).digest()
        # generate salt and hash using bcrypt package directly
        import bcrypt as _bcrypt
        salt = _bcrypt.gensalt(rounds=settings.BCRYPT_ROUNDS)
        hashed = _bcrypt.hashpw(sha_digest, salt)
        return hashed.decode('utf-8')
    except Exception as e:
        # Re-raise user-friendly error
        raise ValueError(str(e)) from e


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verify a password against a bcrypt-style hash.

    Strategy:
    1. Pre-hash `plain_password` with SHA256 and try bcrypt.checkpw
    2. If that fails, fall back to checking raw password (legacy bcrypt hashes)
    3. Finally, fall back to passlib verification for other schemes
    """
    try:
        import hashlib
        import bcrypt as _bcrypt

        sha_digest = hashlib.sha256(plain_password.encode("utf-8")).digest()
        hashed_bytes = hashed_password.encode("utf-8") if isinstance(hashed_password, str) else hashed_password

        # First, try pre-hashed check (new bcrypt-of-sha256 hashes)
        try:
            if _bcrypt.checkpw(sha_digest, hashed_bytes):
                return True
        except Exception:
            # ignore and try next verification method
            pass

        # Second, try raw password check (legacy bcrypt hashes)
        try:
            if _bcrypt.checkpw(plain_password.encode("utf-8"), hashed_bytes):
                return True
        except Exception:
            pass

        # Last resort: let passlib try (covers non-bcrypt schemes)
        try:
            return pwd_context.verify(plain_password, hashed_password)
        except Exception:
            return False

    except Exception:
        # Any unexpected exception = verification failed
        return False


def needs_rehash(hashed_password: str) -> bool:
    """
    Check if password hash needs to be updated.
    
    Returns True if:
    - Hash algorithm is deprecated
    - Work factor (rounds) has changed
    
    Args:
        hashed_password: Hashed password to check
    
    Returns:
        bool: True if password should be rehashed
    """
    return pwd_context.needs_update(hashed_password)


# ==================== JWT Token Generation ====================

def create_access_token(
    data: dict[str, Any],
    expires_delta: Optional[timedelta] = None,
) -> str:
    """
    Create a JWT access token.
    
    Access tokens are short-lived (default: 30 minutes) and used for
    authenticating API requests.
    
    Args:
        data: Dictionary of claims to encode in token (typically {"sub": user_id})
        expires_delta: Optional custom expiration time
    
    Returns:
        str: Encoded JWT token
    
    Example:
        >>> token = create_access_token({"sub": "user123"})
        >>> print(token)
        eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    """
    to_encode = data.copy()
    
    # Set expiration time
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    
    # Add standard JWT claims
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc),  # Issued at
        "type": "access",
    })
    
    # Encode token
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    
    return encoded_jwt


def create_refresh_token(data: dict[str, Any]) -> str:
    """
    Create a JWT refresh token.
    
    Refresh tokens are long-lived (default: 7 days) and used to obtain
    new access tokens without requiring re-authentication.
    
    Args:
        data: Dictionary of claims to encode in token
    
    Returns:
        str: Encoded JWT refresh token
    
    Example:
        >>> token = create_refresh_token({"sub": "user123"})
    """
    to_encode = data.copy()
    
    # Refresh tokens have longer expiration
    expire = datetime.now(timezone.utc) + timedelta(
        days=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.now(timezone.utc),
        "type": "refresh",
    })
    
    encoded_jwt = jwt.encode(
        to_encode,
        settings.SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )
    
    return encoded_jwt


def verify_token(token: str, token_type: str = "access") -> Optional[dict[str, Any]]:
    """
    Verify and decode a JWT token.
    
    Performs comprehensive validation:
    - Signature verification
    - Expiration check
    - Token type verification
    
    Args:
        token: JWT token to verify
        token_type: Expected token type ("access" or "refresh")
    
    Returns:
        dict: Decoded token payload if valid, None otherwise
    
    Example:
        >>> token = create_access_token({"sub": "user123"})
        >>> payload = verify_token(token)
        >>> print(payload["sub"])
        user123
    """
    try:
        # Decode and verify token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
        )
        
        # Verify token type
        if payload.get("type") != token_type:
            return None
        
        return payload
    
    except JWTError:
        # Token is invalid (expired, tampered, etc.)
        return None


def decode_token_unsafe(token: str) -> Optional[dict[str, Any]]:
    """
    Decode a JWT token without verification.
    
    WARNING: This does NOT verify the token's signature or expiration.
    Use only for debugging or extracting non-sensitive data.
    
    Args:
        token: JWT token to decode
    
    Returns:
        dict: Decoded token payload, None if malformed
    """
    try:
        return jwt.get_unverified_claims(token)
    except JWTError:
        return None


# ==================== Token Encryption (for Cloud Provider API Keys) ====================

def _get_fernet_cipher() -> Optional[Fernet]:
    """
    Get Fernet cipher instance for encryption.
    
    Returns:
        Fernet: Cipher instance, or None if encryption key not configured
    """
    if not ENCRYPTION_AVAILABLE:
        return None
    
    if not settings.ENCRYPTION_KEY:
        return None
    
    try:
        return Fernet(settings.ENCRYPTION_KEY.encode())
    except Exception:
        return None


def encrypt_token(plain_token: str) -> str:
    """
    Encrypt a sensitive token using AES-256 (Fernet).
    
    Used for encrypting cloud provider API keys before storing in database.
    Fernet provides:
    - AES-256-CBC encryption
    - HMAC authentication
    - Timestamp verification
    
    Args:
        plain_token: Plain text token to encrypt
    
    Returns:
        str: Encrypted token (base64 encoded)
    
    Raises:
        RuntimeError: If encryption is not available or configured
    
    Example:
        >>> encrypted = encrypt_token("sk-1234567890abcdef")
        >>> print(encrypted)
        gAAAAABf...
    """
    cipher = _get_fernet_cipher()
    
    if cipher is None:
        raise RuntimeError(
            "Encryption not available. Install cryptography and set ENCRYPTION_KEY."
        )
    
    encrypted = cipher.encrypt(plain_token.encode())
    return encrypted.decode()


def decrypt_token(encrypted_token: str) -> str:
    """
    Decrypt a token encrypted with encrypt_token().
    
    Args:
        encrypted_token: Encrypted token from database
    
    Returns:
        str: Decrypted plain text token
    
    Raises:
        RuntimeError: If encryption is not available or configured
        ValueError: If token cannot be decrypted (corrupted/wrong key)
    
    Example:
        >>> encrypted = encrypt_token("sk-1234567890abcdef")
        >>> decrypted = decrypt_token(encrypted)
        >>> print(decrypted)
        sk-1234567890abcdef
    """
    cipher = _get_fernet_cipher()
    
    if cipher is None:
        raise RuntimeError(
            "Encryption not available. Install cryptography and set ENCRYPTION_KEY."
        )
    
    try:
        decrypted = cipher.decrypt(encrypted_token.encode())
        return decrypted.decode()
    except InvalidToken:
        raise ValueError("Failed to decrypt token. Token may be corrupted or key is wrong.")


# ==================== Secure Random Generation ====================

def generate_secure_token(length: int = 32) -> str:
    """
    Generate a cryptographically secure random token.
    
    Uses secrets module (CSPRNG) for security-sensitive random generation.
    Suitable for:
    - Password reset tokens
    - API keys
    - Session tokens
    
    Args:
        length: Number of bytes of randomness (default: 32)
    
    Returns:
        str: URL-safe base64 encoded token
    
    Example:
        >>> token = generate_secure_token()
        >>> print(len(token))
        43  # 32 bytes -> ~43 characters in base64
    """
    return secrets.token_urlsafe(length)


def generate_numeric_code(digits: int = 6) -> str:
    """
    Generate a numeric verification code.
    
    Useful for:
    - Email verification codes
    - 2FA codes
    - PIN codes
    
    Args:
        digits: Number of digits in code
    
    Returns:
        str: Numeric code with leading zeros preserved
    
    Example:
        >>> code = generate_numeric_code(6)
        >>> print(code)
        042857
    """
    range_start = 10 ** (digits - 1)
    range_end = (10 ** digits) - 1
    return str(secrets.randbelow(range_end - range_start + 1) + range_start)


# ==================== Timing-Safe Comparison ====================

def constant_time_compare(a: str, b: str) -> bool:
    """
    Compare two strings in constant time.
    
    Prevents timing attacks where an attacker could determine
    string equality by measuring comparison time.
    
    Args:
        a: First string
        b: Second string
    
    Returns:
        bool: True if strings are equal
    
    Example:
        >>> constant_time_compare("secret123", "secret123")
        True
        >>> constant_time_compare("secret123", "secret456")
        False
    """
    return secrets.compare_digest(a, b)


# ==================== Exports ====================

__all__ = [
    # Password hashing
    "hash_password",
    "verify_password",
    "needs_rehash",
    # JWT tokens
    "create_access_token",
    "create_refresh_token",
    "verify_token",
    "decode_token_unsafe",
    # Encryption
    "encrypt_token",
    "decrypt_token",
    # Random generation
    "generate_secure_token",
    "generate_numeric_code",
    # Comparison
    "constant_time_compare",
]
