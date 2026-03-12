"""Add models and provider_tokens tables for Level 2

Revision ID: 2026_01_31_0002_models_providers
Revises: 2026_01_31_0001_initial_users
Create Date: 2026-01-31

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = '2026_01_31_0002_models_providers'
down_revision: Union[str, None] = '2026_01_31_0001_initial_users'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """
    Create models and provider_tokens tables for Level 2 - Model Management.
    
    Models table: Stores AI models (local GGUF and cloud providers)
    Provider tokens table: Stores encrypted API tokens for cloud providers
    """
    # Create models table
    op.create_table(
        'models',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('model_type', sa.String(length=50), nullable=False, comment="Type: 'local', 'openai', 'anthropic', etc."),
        sa.Column('model_path', sa.String(length=500), nullable=True, comment='File path for local models or API model identifier'),
        sa.Column('model_size', sa.BigInteger(), nullable=True, comment='Size in bytes (for local models)'),
        sa.Column('quantization', sa.String(length=50), nullable=True, comment="Quantization level (e.g., 'Q4_K_M', 'Q5_K_S')"),
        sa.Column('context_window', sa.Integer(), nullable=True, comment='Maximum context length in tokens'),
        sa.Column('parameters', postgresql.JSONB(astext_type=sa.Text()), nullable=True, comment='Model configuration and parameters'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'name', name='unique_user_model_name'),
    )
    op.create_index(op.f('ix_models_user_id'), 'models', ['user_id'], unique=False)
    
    # Create provider_tokens table
    op.create_table(
        'provider_tokens',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('provider_name', sa.String(length=50), nullable=False),
        sa.Column('encrypted_token', sa.Text(), nullable=False),
        sa.Column('token_metadata', postgresql.JSONB(astext_type=sa.Text()), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.text('now()')),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default=sa.text('true')),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id', 'provider_name', name='unique_user_provider'),
    )
    op.create_index(op.f('ix_provider_tokens_user_id'), 'provider_tokens', ['user_id'], unique=False)


def downgrade() -> None:
    """
    Drop models and provider_tokens tables.
    
    WARNING: This will delete all model and provider token data!
    """
    op.drop_index(op.f('ix_provider_tokens_user_id'), table_name='provider_tokens')
    op.drop_table('provider_tokens')
    op.drop_index(op.f('ix_models_user_id'), table_name='models')
    op.drop_table('models')
