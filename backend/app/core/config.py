"""
Configuration Management Module

Production-grade configuration using Pydantic Settings with:
- Environment variable validation
- Type safety
- Secure defaults
- Performance optimization settings
"""

import os
import secrets
from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field, PostgresDsn, field_validator, computed_field, ConfigDict
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application Settings with validation and type safety.
    
    All settings are loaded from environment variables with sensible defaults.
    Optimized for low-end systems (8-16GB RAM, CPU-only).
    """
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",  # Ignore extra env vars
    )
    
    # ==================== Application Settings ====================
    APP_NAME: str = "Local AI Agent Platform"
    APP_VERSION: str = "0.1.0"
    APP_ENV: Literal["development", "staging", "production"] = "development"
    DEBUG: bool = Field(default=False, description="Enable debug mode")
    
    # ==================== Server Settings ====================
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    WORKERS: int = Field(default=1, description="Uvicorn workers (1 for low-end systems)")
    RELOAD: bool = Field(default=True, description="Enable auto-reload in development")
    
    # ==================== Security Settings ====================
    SECRET_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32),
        description="Secret key for JWT signing (MUST be set in production)"
    )
    ENCRYPTION_KEY: str = Field(
        default_factory=lambda: secrets.token_urlsafe(32),
        description="Fernet encryption key for provider tokens (auto-generated if not set)"
    )
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    PASSWORD_MIN_LENGTH: int = 8
    BCRYPT_ROUNDS: int = Field(
        default=12,
        description="Bcrypt rounds (12 is optimal for security/performance)"
    )
    
    # ==================== CORS Settings ====================
    CORS_ORIGINS: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        description="Allowed CORS origins (comma-separated)"
    )
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list[str] = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]
    
    # ==================== Database Settings ====================
    DATABASE_DRIVER: str = "postgresql+asyncpg"
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "ai_agent_db"
    DATABASE_USER: str = "postgres"
    DATABASE_PASSWORD: str = "postgres"
    
    # Database connection pool settings (optimized for low-end systems)
    DB_POOL_SIZE: int = Field(
        default=5,
        description="Connection pool size (reduced from default 10)"
    )
    DB_MAX_OVERFLOW: int = Field(
        default=5,
        description="Max overflow connections"
    )
    DB_POOL_TIMEOUT: int = Field(
        default=30,
        description="Pool connection timeout in seconds"
    )
    DB_POOL_RECYCLE: int = Field(
        default=3600,
        description="Recycle connections after 1 hour"
    )
    DB_ECHO: bool = Field(
        default=False,
        description="Log all SQL queries (disable in production)"
    )
    
    # ==================== Redis Settings ====================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    REDIS_MAX_CONNECTIONS: int = Field(
        default=10,
        description="Redis connection pool size"
    )
    REDIS_DECODE_RESPONSES: bool = True
    
    # Cache settings
    CACHE_TTL: int = Field(
        default=300,
        description="Default cache TTL in seconds (5 minutes)"
    )
    
    # ==================== Celery Settings ====================
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None
    CELERY_TASK_ALWAYS_EAGER: bool = Field(
        default=False,
        description="Execute tasks synchronously (useful for testing)"
    )
    
    # ==================== AI Model Settings ====================
    # Model storage
    MODEL_STORAGE_PATH: str = Field(
        default="./storage/models",
        description="Local directory for AI models"
    )
    MAX_MODEL_SIZE_GB: int = Field(
        default=4,
        description="Maximum model size in GB (optimized for low-end systems)"
    )
    
    # Inference settings (CPU-only optimization)
    INFERENCE_THREADS: int = Field(
        default=4,
        description="Number of CPU threads for inference"
    )
    CONTEXT_WINDOW: int = Field(
        default=2048,
        description="Token context window (reduced for memory efficiency)"
    )
    MAX_TOKENS_PER_REQUEST: int = Field(
        default=512,
        description="Max tokens to generate per request"
    )
    MODEL_LOAD_TIMEOUT: int = Field(
        default=300,
        description="Model loading timeout in seconds"
    )
    MODEL_IDLE_TIMEOUT: int = Field(
        default=300,
        description="Unload model after 5 minutes of inactivity"
    )
    
    # Memory limits
    MAX_MEMORY_USAGE_PERCENT: int = Field(
        default=70,
        description="Maximum memory usage percentage (70% for safety)"
    )
    
    # ==================== LM Studio Integration ====================
    LM_STUDIO_HOST: str = "localhost"
    LM_STUDIO_PORT: int = 1234
    LM_STUDIO_TIMEOUT: int = 60
    
    # ==================== Cloud AI Providers (Optional) ====================
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    
    # ==================== Supabase Settings (Optional) ====================
    SUPABASE_URL: Optional[str] = None
    SUPABASE_KEY: Optional[str] = None
    SUPABASE_JWT_SECRET: Optional[str] = None
    
    # ==================== Logging Settings ====================
    LOG_LEVEL: Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"] = "INFO"
    LOG_FORMAT: Literal["json", "console"] = "console"
    LOG_FILE: Optional[str] = None
    
    # ==================== Rate Limiting ====================
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_PER_MINUTE: int = Field(
        default=60,
        description="Requests per minute per user"
    )
    RATE_LIMIT_PER_HOUR: int = Field(
        default=1000,
        description="Requests per hour per user"
    )
    
    # ==================== File Upload Settings ====================
    MAX_UPLOAD_SIZE_MB: int = Field(
        default=100,
        description="Maximum file upload size in MB"
    )
    UPLOAD_ALLOWED_EXTENSIONS: list[str] = Field(
        default=[".gguf", ".bin", ".safetensors", ".pth", ".pt"],
        description="Allowed file extensions for model uploads"
    )
    
    # ==================== Computed Properties ====================
    
    @computed_field
    @property
    def DATABASE_URL(self) -> str:
        """Construct async PostgreSQL connection URL."""
        return (
            f"{self.DATABASE_DRIVER}://{self.DATABASE_USER}:{self.DATABASE_PASSWORD}"
            f"@{self.DATABASE_HOST}:{self.DATABASE_PORT}/{self.DATABASE_NAME}"
        )
    
    @computed_field
    @property
    def REDIS_URL(self) -> str:
        """Construct Redis connection URL."""
        auth = f":{self.REDIS_PASSWORD}@" if self.REDIS_PASSWORD else ""
        return f"redis://{auth}{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    @computed_field
    @property
    def CELERY_BROKER_URL_COMPUTED(self) -> str:
        """Celery broker URL (defaults to Redis URL)."""
        return self.CELERY_BROKER_URL or self.REDIS_URL
    
    @computed_field
    @property
    def CELERY_RESULT_BACKEND_COMPUTED(self) -> str:
        """Celery result backend (defaults to Redis URL)."""
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL
    
    @computed_field
    @property
    def IS_PRODUCTION(self) -> bool:
        """Check if running in production environment."""
        return self.APP_ENV == "production"
    
    @computed_field
    @property
    def IS_DEVELOPMENT(self) -> bool:
        """Check if running in development environment."""
        return self.APP_ENV == "development"
    
    # ==================== Validators ====================
    
    @field_validator("SECRET_KEY")
    @classmethod
    def validate_secret_key(cls, v: str, info) -> str:
        """Ensure SECRET_KEY is set in production."""
        if info.data.get("APP_ENV") == "production" and len(v) < 32:
            raise ValueError(
                "SECRET_KEY must be at least 32 characters in production. "
                "Generate one with: python -c 'import secrets; print(secrets.token_urlsafe(32))'"
            )
        return v
    
    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v) -> str:
        """Parse CORS origins and store as string for later processing."""
        if isinstance(v, str):
            return v
        if isinstance(v, list):
            return ",".join(v)
        return v
    
    @computed_field
    @property
    def CORS_ORIGINS_LIST(self) -> list[str]:
        """Get CORS origins as a list."""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
    
    @field_validator("BCRYPT_ROUNDS")
    @classmethod
    def validate_bcrypt_rounds(cls, v: int) -> int:
        """Ensure bcrypt rounds are in safe range (4-31)."""
        if not 4 <= v <= 31:
            raise ValueError("BCRYPT_ROUNDS must be between 4 and 31")
        return v
    
    @field_validator("DB_POOL_SIZE")
    @classmethod
    def validate_pool_size(cls, v: int) -> int:
        """Ensure pool size is reasonable."""
        if v < 1:
            raise ValueError("DB_POOL_SIZE must be at least 1")
        if v > 20:
            raise ValueError(
                "DB_POOL_SIZE > 20 may cause issues on low-end systems. "
                "Recommended: 5-10"
            )
        return v
    
    @field_validator("MODEL_STORAGE_PATH")
    @classmethod
    def validate_model_storage(cls, v: str) -> str:
        """Ensure model storage directory exists."""
        path = os.path.abspath(v)
        os.makedirs(path, exist_ok=True)
        return path


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance.
    
    Uses LRU cache to ensure settings are loaded once and reused.
    This is a performance optimization and thread-safe pattern.
    
    Returns:
        Settings: Cached settings instance
    """
    return Settings()


# Global settings instance
settings = get_settings()


# Expose commonly used settings
__all__ = ["Settings", "get_settings", "settings"]
