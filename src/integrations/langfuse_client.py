"""
Langfuse client integration for observability and tracing.
Provides decorators and context managers for tracking LLM operations.
"""

from langfuse import Langfuse
from langfuse.decorators import observe, langfuse_context
from typing import Optional, Any, Dict
from functools import wraps
import logging

from ..config.settings import get_settings

logger = logging.getLogger(__name__)


class LangfuseClient:
    """Wrapper for Langfuse client with initialization and helper methods."""
    
    _instance: Optional['LangfuseClient'] = None
    _client: Optional[Langfuse] = None
    
    def __new__(cls):
        """Singleton pattern to ensure one Langfuse instance."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Langfuse client if configured."""
        if self._client is None:
            self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the Langfuse client with settings."""
        settings = get_settings()
        
        if not settings.is_langfuse_configured:
            logger.warning("Langfuse is not configured. Tracing will be disabled.")
            self._client = None
            return
        
        try:
            self._client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host,
            )
            logger.info(f"Langfuse initialized successfully for project: {settings.langfuse_project_name}")
        except Exception as e:
            logger.error(f"Failed to initialize Langfuse: {e}")
            self._client = None
    
    @property
    def client(self) -> Optional[Langfuse]:
        """Get the Langfuse client instance."""
        return self._client
    
    @property
    def is_enabled(self) -> bool:
        """Check if Langfuse is enabled and configured."""
        return self._client is not None
    
    def flush(self):
        """Flush any pending traces to Langfuse."""
        if self._client:
            try:
                self._client.flush()
            except Exception as e:
                logger.error(f"Error flushing Langfuse traces: {e}")


# Global instance
_langfuse_client = LangfuseClient()


def get_langfuse_client() -> LangfuseClient:
    """Get the global Langfuse client instance."""
    return _langfuse_client


def trace_operation(name: Optional[str] = None, **trace_kwargs):
    """
    Decorator to trace a function/operation in Langfuse.
    
    Usage:
        @trace_operation(name="my_workflow")
        def my_function():
            pass
    """
    def decorator(func):
        # Use Langfuse's @observe decorator if client is enabled
        if _langfuse_client.is_enabled:
            return observe(name=name or func.__name__, **trace_kwargs)(func)
        else:
            # If Langfuse is not enabled, return the original function
            @wraps(func)
            def wrapper(*args, **kwargs):
                return func(*args, **kwargs)
            return wrapper
    return decorator


def log_generation(
    name: str,
    model: str,
    input_text: str,
    output_text: str,
    metadata: Optional[Dict[str, Any]] = None,
    **kwargs
):
    """
    Log a generation (LLM call) to Langfuse.
    
    Args:
        name: Name of the generation
        model: Model identifier
        input_text: Input prompt
        output_text: Model output
        metadata: Additional metadata
        **kwargs: Additional Langfuse generation parameters
    """
    client = get_langfuse_client()
    if not client.is_enabled:
        return
    
    try:
        langfuse_context.update_current_observation(
            name=name,
            input=input_text,
            output=output_text,
            model=model,
            metadata=metadata or {},
            **kwargs
        )
    except Exception as e:
        logger.error(f"Error logging generation to Langfuse: {e}")


def log_score(
    name: str,
    value: float,
    comment: Optional[str] = None,
    **kwargs
):
    """
    Log a score to Langfuse.
    
    Args:
        name: Score name
        value: Score value
        comment: Optional comment
        **kwargs: Additional Langfuse score parameters
    """
    client = get_langfuse_client()
    if not client.is_enabled:
        return
    
    try:
        langfuse_context.score_current_observation(
            name=name,
            value=value,
            comment=comment,
            **kwargs
        )
    except Exception as e:
        logger.error(f"Error logging score to Langfuse: {e}")
