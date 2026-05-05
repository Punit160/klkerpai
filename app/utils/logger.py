"""Structured logging configuration"""

import json
import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict
from pythonjsonlogger import jsonlogger


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with additional context"""

    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        """Add custom fields to log record"""
        super().add_fields(log_record, record, message_dict)
        
        # Add timestamp
        log_record['timestamp'] = datetime.now(timezone.utc).isoformat()
        
        # Add log level
        log_record['level'] = record.levelname
        
        # Add logger name
        log_record['logger'] = record.name
        
        # Add function and line number
        log_record['function'] = record.funcName
        log_record['line'] = record.lineno


def get_logger(name: str) -> logging.Logger:
    """
    Get a configured logger instance with JSON formatting
    
    Args:
        name: Logger name (typically __name__)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    
    # Only configure if not already configured
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        formatter = CustomJsonFormatter('%(timestamp)s %(level)s %(logger)s %(message)s')
        handler.setFormatter(formatter)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    
    return logger


def log_operation(logger: logging.Logger, operation: str, **kwargs) -> None:
    """
    Log an operation with structured data
    
    Args:
        logger: Logger instance
        operation: Operation name
        **kwargs: Additional context data
    """
    log_data = {
        'operation': operation,
        **kwargs
    }
    logger.info(json.dumps(log_data))


def log_error(logger: logging.Logger, operation: str, error: Exception, **kwargs) -> None:
    """
    Log an error with structured data
    
    Args:
        logger: Logger instance
        operation: Operation name
        error: Exception instance
        **kwargs: Additional context data
    """
    log_data = {
        'operation': operation,
        'error': str(error),
        'error_type': type(error).__name__,
        **kwargs
    }
    logger.error(json.dumps(log_data))
