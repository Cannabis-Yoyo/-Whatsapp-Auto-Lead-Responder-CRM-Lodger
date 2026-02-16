"""Centralized logging configuration."""
import logging
import os
from logging.handlers import RotatingFileHandler
from pathlib import Path


def setup_logger(app):
    """Setup application logging with rotation."""
    
    # Create logs directory if it doesn't exist
    log_dir = Path(app.config.get('LOG_FILE', 'logs/app.log')).parent
    log_dir.mkdir(parents=True, exist_ok=True)
    
    # Configure log level
    log_level = getattr(logging, app.config.get('LOG_LEVEL', 'INFO'))
    
    # File handler with rotation (10MB max, keep 5 backups)
    file_handler = RotatingFileHandler(
        app.config.get('LOG_FILE', 'logs/app.log'),
        maxBytes=10 * 1024 * 1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(log_level)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    
    # Format
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s in %(module)s: %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to app logger
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)
    app.logger.setLevel(log_level)
    
    # Prevent duplicate logs
    app.logger.propagate = False
    
    return app.logger


def get_logger(name):
    """Get a logger instance."""
    return logging.getLogger(name)
