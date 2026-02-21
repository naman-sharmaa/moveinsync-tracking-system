"""
Configuration Module
Handles all application settings with validation and type safety.
Implements singleton pattern for efficient configuration access.

Complexity Analysis:
- Space: O(1) - Single instance via singleton pattern
- Time: O(1) - Constant time access to cached settings
"""
from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import Optional


class Settings(BaseSettings):
    """
    Application Configuration Class
    
    Uses Pydantic for automatic validation and type checking.
    Implements singleton pattern via @lru_cache for efficiency.
    """
    
    # Application Settings
    app_name: str = "MoveInsync Vehicle Tracking System"
    app_version: str = "1.0.0"
    debug: bool = True
    environment: str = "development"
    
    # Server Configuration
    host: str = "0.0.0.0"
    port: int = 8000
    
    # Database Configuration
    database_url: str = "sqlite+aiosqlite:///./moveinsync.db"
    
    # Redis Configuration (Caching)
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_db: int = 0
    redis_password: Optional[str] = None
    cache_ttl: int = 300  # 5 minutes default TTL
    
    # Security & Authentication
    secret_key: str = "your-secret-key-change-in-production-09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    
    # Geofence Configuration
    geofence_radius_meters: float = 100.0
    location_update_interval_seconds: int = 10
    max_speed_threshold_kmph: float = 120.0
    
    # Trip Auto-Closure Settings
    auto_closure_timeout_minutes: int = 15
    idle_detection_threshold_seconds: int = 300
    
    # Monitoring
    enable_metrics: bool = True
    metrics_port: int = 9090
    log_level: str = "INFO"
    
    # Rate Limiting
    rate_limit_per_minute: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Get cached settings instance (Singleton Pattern)
    
    Returns:
        Settings: Application configuration object
        
    Complexity: O(1) - Cached after first call
    """
    return Settings()
