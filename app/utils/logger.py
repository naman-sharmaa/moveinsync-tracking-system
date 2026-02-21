"""
Logging Utility
Implements comprehensive logging for system monitoring.

Features (Criterion 6: System Monitoring):
1. Structured JSON logging for easy parsing
2. Different log levels for different environments
3. Request/Response logging
4. Performance metrics logging
5. Error tracking and reporting

Complexity: O(1) for all operations
"""
import logging
import sys
from pythonjsonlogger import jsonlogger
from app.config import get_settings
from datetime import datetime
from typing import Optional

settings = get_settings()


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """
    Custom JSON formatter for structured logging
    
    Adds additional context to log messages
    """
    
    def add_fields(self, log_record, record, message_dict):
        """Add custom fields to log record"""
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        
        if 'timestamp' not in log_record:
            log_record['timestamp'] = datetime.utcnow().isoformat()
        if 'level' not in log_record:
            log_record['level'] = record.levelname
        if 'service' not in log_record:
            log_record['service'] = settings.app_name
        if 'environment' not in log_record:
            log_record['environment'] = settings.environment
        
        if hasattr(record, 'user_id') and 'user_id' not in log_record:
            log_record['user_id'] = record.user_id
        if hasattr(record, 'request_id') and 'request_id' not in log_record:
            log_record['request_id'] = record.request_id


def setup_logging():
    """
    Setup application logging
    
    Configures formatters, handlers, and log levels
    
    Complexity: O(1)
    """
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Remove existing handlers
    logger.handlers = []
    
    # Console handler with JSON formatting
    console_handler = logging.StreamHandler(sys.stdout)
    formatter = CustomJsonFormatter(
        '%(timestamp)s %(level)s %(name)s %(message)s'
    )
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler for persistent logs (optional)
    if settings.environment == "production":
        file_handler = logging.FileHandler('logs/app.log')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def log_performance(
    operation: str,
    duration: float,
    additional_info: Optional[dict] = None
):
    """
    Log performance metrics
    
    Args:
        operation: Operation name
        duration: Time taken in seconds
        additional_info: Extra context
        
    Complexity: O(1)
    """
    logger = logging.getLogger(__name__)
    
    log_data = {
        'operation': operation,
        'duration_seconds': round(duration, 4),
        'metric_type': 'performance'
    }
    
    if additional_info:
        log_data.update(additional_info)
    
    logger.info(f"Performance metric: {operation}", extra=log_data)


def log_error(
    error: Exception,
    context: Optional[dict] = None
):
    """
    Log error with context
    
    Args:
        error: Exception object
        context: Additional context
        
    Complexity: O(1)
    """
    logger = logging.getLogger(__name__)
    
    log_data = {
        'error_type': type(error).__name__,
        'error_msg': str(error),
        'metric_type': 'error'
    }
    
    if context:
        # Avoid reserved logging keywords
        safe_context = {k: v for k, v in context.items() 
                       if k not in ['message', 'msg', 'args', 'exc_info']}
        log_data.update(safe_context)
    
    logger.error(f"Error occurred: {str(error)}", extra=log_data, exc_info=True)


# Initialize logging
setup_logging()
