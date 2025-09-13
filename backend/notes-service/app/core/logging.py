"""
Structured JSON Logging Configuration for Notes Service
"""

import logging
import sys
from datetime import datetime, timezone
from typing import Any, Dict
from pythonjsonlogger import jsonlogger

class CustomJsonFormatter(jsonlogger.JsonFormatter):
    """Custom JSON formatter with service name and additional metadata"""
    
    def add_fields(self, log_record: Dict[str, Any], record: logging.LogRecord, message_dict: Dict[str, Any]) -> None:
        super().add_fields(log_record, record, message_dict)
        
        # Add service identifier (different based on logger)
        if record.name.startswith('uvicorn'):
            log_record['ms-name'] = 'notes-service-uvicorn'
        elif record.name.startswith('sqlalchemy'):
            log_record['ms-name'] = 'notes-service-db'
        elif record.name.startswith('fastapi'):
            log_record['ms-name'] = 'notes-service-fastapi'
        elif record.name.startswith('opensearch'):
            log_record['ms-name'] = 'notes-service-search'
        elif record.name.startswith('httpx'):
            log_record['ms-name'] = 'notes-service-http'
        else:
            log_record['ms-name'] = 'notes-service'
        
        # Add timestamp in ISO format
        log_record['timestamp'] = datetime.now(timezone.utc).isoformat() + 'Z'
        
        # Add level name
        log_record['level'] = record.levelname
        
        # Add logger name (module path)
        log_record['logger'] = record.name
        
        # Add file and line info for debugging
        if record.levelno >= logging.DEBUG:
            log_record['file'] = f"{record.filename}:{record.lineno}"
            log_record['function'] = record.funcName

def setup_logging(log_level: str = "INFO") -> None:
    """Setup structured JSON logging for the notes service"""
    
    # Convert string level to logging constant
    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    
    # Create custom formatter
    formatter = CustomJsonFormatter(
        fmt='%(timestamp)s %(level)s %(ms-name)s %(logger)s %(message)s',
        datefmt='%Y-%m-%dT%H:%M:%SZ'
    )
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Create console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    
    # Add handler to root logger
    root_logger.addHandler(console_handler)
    
    # Configure uvicorn and other loggers to use our JSON formatter
    for logger_name in ['uvicorn', 'uvicorn.access', 'uvicorn.error', 'fastapi']:
        external_logger = logging.getLogger(logger_name)
        external_logger.setLevel(numeric_level)
        # Remove existing handlers
        for handler in external_logger.handlers[:]:
            external_logger.removeHandler(handler)
        # Add our JSON handler
        external_logger.addHandler(console_handler)
        external_logger.propagate = False
    
    # Configure OpenSearch and HTTP clients
    for logger_name in ['opensearch', 'httpx', 'httpcore']:
        external_logger = logging.getLogger(logger_name)
        external_logger.setLevel(logging.WARNING)  # Less verbose for external services
        # Remove existing handlers
        for handler in external_logger.handlers[:]:
            external_logger.removeHandler(handler)
        # Add our JSON handler
        external_logger.addHandler(console_handler)
        external_logger.propagate = False
    
    # Keep SQLAlchemy quiet but in JSON format when it does log
    for logger_name in ['sqlalchemy.engine', 'sqlalchemy.pool', 'sqlalchemy.dialects']:
        sql_logger = logging.getLogger(logger_name)
        sql_logger.setLevel(logging.WARNING)
        # Remove existing handlers
        for handler in sql_logger.handlers[:]:
            sql_logger.removeHandler(handler)
        # Add our JSON handler
        sql_logger.addHandler(console_handler)
        sql_logger.propagate = False

def get_logger(name: str) -> logging.Logger:
    """Get a logger instance for a specific module"""
    return logging.getLogger(name)
