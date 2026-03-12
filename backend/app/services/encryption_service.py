"""
Encryption Service - Token encryption/decryption for provider tokens

Uses AES-256 encryption with Fernet (symmetric encryption).
"""

import base64
from typing import Optional

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

from app.core.config import settings
from app.core.exceptions import ModelException


class EncryptionService:
    """
    Service for encrypting and decrypting sensitive data (API tokens).
    
    Uses Fernet (symmetric encryption based on AES-256) to:
    - Encrypt provider API tokens before storage
    - Decrypt tokens when needed for API calls
    
    Key derivation uses PBKDF2 with 100,000 iterations.
    """
    
    def __init__(self, encryption_key: Optional[str] = None):
        """
        Initialize encryption service.
        
        Args:
            encryption_key: Optional encryption key (defaults to settings)
        
        Raises:
            InternalServerException: If encryption key not configured
        """
        key = encryption_key or settings.ENCRYPTION_KEY
        
        if not key:
            raise ModelException(
                detail="Encryption key not configured"
            )
        
        # Derive Fernet key from encryption key
        self._fernet = self._create_fernet(key)
    
    @staticmethod
    def _create_fernet(encryption_key: str) -> Fernet:
        """
        Create Fernet instance from encryption key.
        
        Uses PBKDF2 to derive a 32-byte key suitable for Fernet.
        
        Args:
            encryption_key: Base encryption key
        
        Returns:
            Fernet instance
        """
        # Convert encryption key to bytes
        key_bytes = encryption_key.encode()
        
        # Use PBKDF2 to derive Fernet key (32 bytes)
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=b"agentic-system-salt",  # Fixed salt for deterministic keys
            iterations=100000,
        )
        derived_key = kdf.derive(key_bytes)
        
        # Base64 encode for Fernet
        fernet_key = base64.urlsafe_b64encode(derived_key)
        
        return Fernet(fernet_key)
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt plaintext string.
        
        Args:
            plaintext: String to encrypt (e.g., API token)
        
        Returns:
            Encrypted string (base64-encoded)
        
        Raises:
            ModelException: If encryption fails
        """
        try:
            plaintext_bytes = plaintext.encode()
            encrypted_bytes = self._fernet.encrypt(plaintext_bytes)
            return encrypted_bytes.decode()
        except Exception as e:
            raise ModelException(
                detail=f"Failed to encrypt data: {str(e)}"
            )
    
    def decrypt(self, encrypted: str) -> str:
        """
        Decrypt encrypted string.
        
        Args:
            encrypted: Encrypted string (base64-encoded)
        
        Returns:
            Decrypted plaintext string
        
        Raises:
            ModelException: If decryption fails
        """
        try:
            encrypted_bytes = encrypted.encode()
            decrypted_bytes = self._fernet.decrypt(encrypted_bytes)
            return decrypted_bytes.decode()
        except InvalidToken:
            raise ModelException(
                detail="Invalid or corrupted encrypted token"
            )
        except Exception as e:
            raise ModelException(
                detail=f"Failed to decrypt data: {str(e)}"
            )


# ==================== Exports ====================

__all__ = ["EncryptionService"]
