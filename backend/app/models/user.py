"""
User Model - SQLAlchemy ORM

Database model for user authentication and profile management.
Optimized with proper indexes and constraints.
"""

from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, Index, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base

if TYPE_CHECKING:
    # Avoid circular imports for type hints
    from app.models.agent import Agent  # noqa: F401


class User(Base):
    """
    User model for authentication and profile management.
    
    Attributes:
        id: Primary key
        email: Unique email address (indexed)
        username: Unique username (indexed)
        password_hash: Bcrypt hashed password
        is_active: Account activation status
        is_admin: Administrator flag
        created_at: Account creation timestamp
        updated_at: Last update timestamp
        last_login: Last successful login timestamp
    """
    
    __tablename__ = "users"
    
    # ==================== Primary Key ====================
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True,
        autoincrement=True,
    )
    
    # ==================== Authentication Fields ====================
    email: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique email address for authentication",
    )
    
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        index=True,
        comment="Unique username for display and authentication",
    )
    
    password_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="Bcrypt hashed password (never store plain text)",
    )
    
    # ==================== Profile Fields ====================
    full_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
        comment="Optional full name for display",
    )
    
    bio: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        comment="Optional user biography",
    )
    
    avatar_url: Mapped[str | None] = mapped_column(
        String(512),
        nullable=True,
        comment="Optional avatar image URL",
    )
    
    # ==================== Status Fields ====================
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
        comment="Account active status (for soft deletion)",
    )
    
    is_admin: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Administrator privileges flag",
    )
    
    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
        comment="Email verification status",
    )
    
    # ==================== Timestamps ====================
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Account creation timestamp",
    )
    
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
        comment="Last profile update timestamp",
    )
    
    last_login: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
        comment="Last successful login timestamp",
    )
    
    # ==================== Relationships ====================
    # Level 2: Model Management
    models: Mapped[list["Model"]] = relationship(back_populates="user", lazy="select", cascade="all, delete-orphan")
    provider_tokens: Mapped[list["ProviderToken"]] = relationship(back_populates="user", lazy="select", cascade="all, delete-orphan")
    # Level 3+: Additional relationships will be added
    # agents: Mapped[list["Agent"]] = relationship(back_populates="user", lazy="selectin")
    
    # ==================== Table Indexes ====================
    __table_args__ = (
        # Composite index for frequent query patterns
        Index("ix_users_email_active", "email", "is_active"),
        Index("ix_users_username_active", "username", "is_active"),
        # Index for admin queries
        Index("ix_users_is_admin", "is_admin"),
    )
    
    # ==================== Methods ====================
    
    def __repr__(self) -> str:
        """String representation for debugging."""
        return f"<User(id={self.id}, email={self.email}, username={self.username})>"
    
    def to_dict(self) -> dict:
        """
        Convert user to dictionary (excluding sensitive data).
        
        Returns:
            dict: User data without password_hash
        """
        return {
            "id": self.id,
            "email": self.email,
            "username": self.username,
            "full_name": self.full_name,
            "bio": self.bio,
            "avatar_url": self.avatar_url,
            "is_active": self.is_active,
            "is_admin": self.is_admin,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }
    
    @property
    def is_authenticated(self) -> bool:
        """Check if user is authenticated (always True for retrieved user)."""
        return True


# ==================== Exports ====================

__all__ = ["User"]
