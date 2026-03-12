"""
Model ORM Model

SQLAlchemy model for AI models (local and cloud).
Stores metadata about models available to users.
"""

from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import BigInteger, Boolean, ForeignKey, Integer, String, Text, text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Model(Base):
    """
    AI Model ORM Model.
    
    Represents both local models (GGUF files) and cloud provider models.
    Stores metadata for model selection and configuration.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to users table
        name: Model display name (unique per user)
        model_type: Type of model ('local', 'openai', 'anthropic', etc.)
        model_path: File path for local models
        model_size: Size in bytes
        quantization: Quantization level (e.g., 'Q4_K_M', 'Q5_K_S')
        context_window: Maximum context length
        parameters: JSON metadata (model params, config)
        created_at: Timestamp of creation
        is_active: Soft delete flag
    
    Example:
        Local model:
        model = Model(
            user_id=1,
            name="Llama-2-7B-Q4",
            model_type="local",
            model_path="/models/llama-2-7b-chat.Q4_K_M.gguf",
            model_size=4368709120,
            quantization="Q4_K_M",
            context_window=4096,
            parameters={"temperature": 0.7, "top_p": 0.9}
        )
        
        Cloud model:
        model = Model(
            user_id=1,
            name="GPT-4",
            model_type="openai",
            model_path="gpt-4",
            context_window=8192,
            parameters={"max_tokens": 4096}
        )
    """
    
    __tablename__ = "models"
    
    # Primary key
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    
    # Foreign keys
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    
    # Model identification
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    model_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        comment="Type: 'local', 'openai', 'anthropic', 'claude', etc."
    )
    
    # Local model specifics
    model_path: Mapped[Optional[str]] = mapped_column(
        String(500),
        nullable=True,
        comment="File path for local models or API model identifier"
    )
    model_size: Mapped[Optional[int]] = mapped_column(
        BigInteger,
        nullable=True,
        comment="Size in bytes (for local models)"
    )
    quantization: Mapped[Optional[str]] = mapped_column(
        String(50),
        nullable=True,
        comment="Quantization level (e.g., 'Q4_K_M', 'Q5_K_S')"
    )
    
    # Model capabilities
    context_window: Mapped[Optional[int]] = mapped_column(
        Integer,
        nullable=True,
        comment="Maximum context length in tokens"
    )
    
    # Additional metadata (JSON)
    parameters: Mapped[Optional[dict]] = mapped_column(
        JSONB,
        nullable=True,
        comment="Model configuration and parameters"
    )
    
    # Timestamps
    created_at: Mapped[datetime] = mapped_column(
        nullable=False,
        server_default=text("NOW()")
    )
    
    # Soft delete
    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        server_default=text("TRUE")
    )
    
    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="models")
    # Note: Agent relationship will be added in Level 3 (Agent Creation)
    
    # Constraints (handled in migration)
    # UNIQUE(user_id, name) - enforced in database
    
    def __repr__(self) -> str:
        return f"<Model(id={self.id}, name='{self.name}', type='{self.model_type}')>"
