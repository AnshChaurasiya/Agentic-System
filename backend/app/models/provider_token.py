"""
Provider Token ORM Model

SQLAlchemy model for cloud provider API tokens.
Stores encrypted tokens for OpenAI, Anthropic, etc.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ProviderToken(Base):
    """
    Cloud Provider Token ORM Model.
    
    Stores encrypted API tokens for cloud AI providers.
    Tokens are encrypted using AES-256 before storage.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        provider_name: Provider identifier ('openai', 'anthropic', etc.)
        encrypted_token: AES-256 encrypted API token
        token_metadata: JSON metadata (usage limits, expiry, etc.)
        created_at: Timestamp of creation
        updated_at: Timestamp of last update
        is_active: Soft delete flag
    
    Example:
        token = ProviderToken(
            user_id=1,
            provider_name="openai",
            encrypted_token="<encrypted_base64>",
            token_metadata={
                "rate_limit": 3500,
                "model_access": ["gpt-4", "gpt-3.5-turbo"]
            }
        )
    """
    
    __tablename__ = "provider_tokens"
    
    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Provider identification
    provider_name: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Provider: 'openai', 'anthropic', 'huggingface', etc."
    )
    
    # Encrypted token (AES-256)
    encrypted_token: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="AES-256 encrypted API token"
    )
    
    # Token metadata (JSON)
    token_metadata: Mapped[Optional[dict]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Token metadata: usage limits, expiry, model access, etc."
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=text("NOW()")
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=text("NOW()"),
        onupdate=datetime.now(timezone.utc)
    )
    
    # Soft delete
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("TRUE")
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="provider_tokens")
    
    # Constraints (handled in migration)
    # UNIQUE(user_id, provider_name) - only one token per provider per user
    
    def __repr__(self) -> str:
        return f"<ProviderToken(id={self.id}, provider='{self.provider_name}', user_id={self.user_id})>"
