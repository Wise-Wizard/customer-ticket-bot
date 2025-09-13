"""
Error handling utilities for the Customer Support Copilot application.
"""

import time
import functools
from typing import Any, Callable, Optional, Type
import streamlit as st

from utils.logging_config import get_logger

logger = get_logger(__name__)

class RetryableError(Exception):
    """Exception that indicates the operation should be retried."""
    pass

class ConfigurationError(Exception):
    """Exception for configuration-related errors."""
    pass

class APIError(Exception):
    """Exception for API-related errors."""
    pass

def retry_with_backoff(
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
    exponential_base: float = 2.0,
    retryable_exceptions: tuple = (RetryableError, Exception)
):
    """
    Decorator to retry function calls with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        exponential_base: Base for exponential backoff
        retryable_exceptions: Tuple of exceptions that should trigger retry
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except retryable_exceptions as e:
                    last_exception = e
                    
                    if attempt == max_retries:
                        logger.error(f"Function {func.__name__} failed after {max_retries} retries: {e}")
                        raise e
                    
                    delay = min(base_delay * (exponential_base ** attempt), max_delay)
                    logger.warning(f"Attempt {attempt + 1} failed for {func.__name__}: {e}. Retrying in {delay:.2f}s...")
                    time.sleep(delay)
                except Exception as e:
                    # Non-retryable exception
                    logger.error(f"Non-retryable error in {func.__name__}: {e}")
                    raise e
            
            # Should never reach here, but just in case
            raise last_exception
        
        return wrapper
    return decorator

def handle_streamlit_errors(func: Callable) -> Callable:
    """
    Decorator to handle errors in Streamlit components gracefully.
    
    Args:
        func: Function to wrap with error handling
        
    Returns:
        Wrapped function with error handling
    """
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ConfigurationError as e:
            st.error(f"Configuration Error: {e}")
            st.info("Please check your environment variables and configuration settings.")
            logger.error(f"Configuration error in {func.__name__}: {e}")
            return None
        except APIError as e:
            st.error(f"API Error: {e}")
            st.info("There seems to be an issue with the external API. Please try again later.")
            logger.error(f"API error in {func.__name__}: {e}")
            return None
        except Exception as e:
            st.error(f"An unexpected error occurred: {e}")
            st.info("Please refresh the page and try again. If the problem persists, contact support.")
            logger.error(f"Unexpected error in {func.__name__}: {e}")
            return None
    
    return wrapper

class ErrorHandler:
    """Centralized error handler for the application."""
    
    @staticmethod
    def log_and_display_error(
        error: Exception,
        user_message: str = "An error occurred",
        context: str = "",
        show_details: bool = False
    ):
        """
        Log an error and display appropriate message to user.
        
        Args:
            error: The exception that occurred
            user_message: User-friendly error message
            context: Additional context about where the error occurred
            show_details: Whether to show technical details to user
        """
        # Log the full error
        if context:
            logger.error(f"Error in {context}: {error}")
        else:
            logger.error(f"Error: {error}")
        
        # Display user-friendly message
        if show_details:
            st.error(f"{user_message}: {error}")
        else:
            st.error(user_message)
    
    @staticmethod
    def handle_api_timeout(operation_name: str, timeout_seconds: int = 30):
        """
        Handle API timeout scenarios.
        
        Args:
            operation_name: Name of the operation that timed out
            timeout_seconds: Timeout duration
        """
        message = f"The {operation_name} operation is taking longer than expected (>{timeout_seconds}s). This might be due to high API load."
        st.warning(message)
        st.info("Please wait a moment and try again. The system may be processing a high volume of requests.")
        logger.warning(f"Timeout in {operation_name} after {timeout_seconds}s")
    
    @staticmethod
    def handle_rate_limit_error(service_name: str):
        """
        Handle rate limiting errors.
        
        Args:
            service_name: Name of the service that hit rate limits
        """
        message = f"Rate limit reached for {service_name}. Please wait a moment before trying again."
        st.warning(message)
        st.info("The system is temporarily limiting requests to ensure fair usage. This is normal during high traffic.")
        logger.warning(f"Rate limit hit for {service_name}")
    
    @staticmethod
    def validate_input(
        value: Any,
        validator: Callable[[Any], bool],
        error_message: str,
        field_name: str = "input"
    ) -> bool:
        """
        Validate input and show error if invalid.
        
        Args:
            value: Value to validate
            validator: Validation function that returns True if valid
            error_message: Error message to show if invalid
            field_name: Name of the field being validated
            
        Returns:
            True if valid, False otherwise
        """
        try:
            if not validator(value):
                st.error(f"Invalid {field_name}: {error_message}")
                return False
            return True
        except Exception as e:
            st.error(f"Validation error for {field_name}: {e}")
            logger.error(f"Validation error for {field_name}: {e}")
            return False

def safe_execute(
    func: Callable,
    fallback_value: Any = None,
    error_message: str = "Operation failed",
    log_errors: bool = True
) -> Any:
    """
    Safely execute a function with error handling.
    
    Args:
        func: Function to execute
        fallback_value: Value to return if function fails
        error_message: Error message for logging
        log_errors: Whether to log errors
        
    Returns:
        Function result or fallback value
    """
    try:
        return func()
    except Exception as e:
        if log_errors:
            logger.error(f"{error_message}: {e}")
        return fallback_value

def graceful_degradation(
    primary_func: Callable,
    fallback_func: Callable,
    error_message: str = "Primary operation failed, using fallback"
) -> Any:
    """
    Execute primary function with fallback on failure.
    
    Args:
        primary_func: Primary function to try
        fallback_func: Fallback function if primary fails
        error_message: Error message for logging
        
    Returns:
        Result from primary or fallback function
    """
    try:
        return primary_func()
    except Exception as e:
        logger.warning(f"{error_message}: {e}")
        try:
            return fallback_func()
        except Exception as fallback_error:
            logger.error(f"Fallback also failed: {fallback_error}")
            raise fallback_error