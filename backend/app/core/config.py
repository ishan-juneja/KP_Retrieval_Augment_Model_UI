"""
Configuration management for KP RAG Dashboard Backend
Uses Pydantic Settings for environment variable validation
"""

from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    # Application Settings
    app_name: str = Field(default="KP RAG Dashboard Backend", description="Application name")
    environment: str = Field(default="development", description="Environment (development/staging/production)")
    debug: bool = Field(default=True, description="Debug mode")
    
    # Server Settings
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")
    
    # Database Settings
    database_url: str = Field(
        default="postgresql+asyncpg://raguser:ragpass@localhost:5432/ragdb",
        description="Database connection URL"
    )
    database_echo: bool = Field(default=False, description="Echo SQL queries")
    
    # CORS Settings
    allowed_origins: List[str] = Field(
        default=["http://localhost:3000", "http://127.0.0.1:3000"],
        description="Allowed CORS origins"
    )
    
    # RAG Pipeline Settings (inherited from existing system)
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    pinecone_api_key: Optional[str] = Field(default=None, description="Pinecone API key")
    pinecone_index_name: Optional[str] = Field(default=None, description="Pinecone index name")
    
    # Default RAG Parameters
    default_namespace: str = Field(default="knowledge-articles", description="Default Pinecone namespace")
    default_top_k: int = Field(default=5, description="Default number of results to retrieve")
    default_model: str = Field(default="gpt-3.5-turbo", description="Default OpenAI model")
    
    # File Upload Settings
    max_file_size: int = Field(default=10 * 1024 * 1024, description="Maximum file size in bytes (10MB)")
    upload_dir: str = Field(default="./uploads", description="Directory for file uploads")
    
    # Background Job Settings
    redis_url: str = Field(default="redis://localhost:6379", description="Redis URL for background jobs")
    celery_broker_url: str = Field(default="redis://localhost:6379", description="Celery broker URL")
    celery_result_backend: str = Field(default="redis://localhost:6379", description="Celery result backend")
    
    # Security Settings
    secret_key: str = Field(
        default="your-secret-key-change-in-production",
        description="Secret key for JWT tokens"
    )
    access_token_expire_minutes: int = Field(default=1440, description="Access token expiration in minutes")
    
    # Logging Settings
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log format"
    )
    
    # Rate Limiting Settings
    rate_limit_enabled: bool = Field(default=True, description="Enable rate limiting")
    rate_limit_requests: int = Field(default=100, description="Rate limit requests per minute")
    
    # Cache Settings
    cache_enabled: bool = Field(default=True, description="Enable caching")
    cache_ttl: int = Field(default=300, description="Cache TTL in seconds")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


# Create global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Get application settings instance
    Used for dependency injection in FastAPI
    """
    return settings


# Validate critical settings on import
def validate_settings():
    """
    Validate critical settings and provide warnings
    """
    warnings = []
    
    # Check if in production with debug mode
    if settings.environment == "production" and settings.debug:
        warnings.append("⚠️ Debug mode is enabled in production environment")
    
    # Check for default secret key in production
    if settings.environment == "production" and settings.secret_key == "your-secret-key-change-in-production":
        warnings.append("⚠️ Using default secret key in production environment")
    
    # Check for RAG API keys
    if not settings.openai_api_key:
        warnings.append("⚠️ OpenAI API key not configured - RAG functionality may be limited")
    
    if not settings.pinecone_api_key:
        warnings.append("⚠️ Pinecone API key not configured - RAG functionality may be limited")
    
    # Print warnings
    for warning in warnings:
        print(warning)
    
    return len(warnings) == 0


# Validate on import
validate_settings() 