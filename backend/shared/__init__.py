"""
Shared utilities for all microservices
"""
from .redis_client import get_redis_client, close_redis_client, health_check
from .session_manager import SessionManager, session_manager
from .exception_handlers import register_exception_handlers
from .exceptions import (
    ResumeNotFoundError,
    InvalidFileTypeError,
    FileSizeLimitError,
    LLMProcessingError,
    CacheError,
    DatabaseError
)

__all__ = [
    "get_redis_client",
    "close_redis_client",
    "health_check",
    "SessionManager",
    "session_manager",
     "register_exception_handlers",
    "ResumeNotFoundError",
    "InvalidFileTypeError",
    "FileSizeLimitError",
    "LLMProcessingError",
    "CacheError",
    "DatabaseError"
]
