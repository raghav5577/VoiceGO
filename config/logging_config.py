"""Structured logging configuration with loguru."""

import sys
from pathlib import Path

from loguru import logger


def setup_logging(
    level: str = "INFO",
    json_output: bool = False,
    log_file: Path | None = None,
) -> None:
    """Configure application logging.
    
    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR)
        json_output: If True, output logs as JSON
        log_file: Optional file path for log output
    """
    # Remove default handler
    logger.remove()
    
    # Console format
    if json_output:
        format_str = "{message}"
        logger.add(
            sys.stdout,
            format=format_str,
            level=level,
            serialize=True,
        )
    else:
        format_str = (
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
            "<level>{message}</level>"
        )
        logger.add(
            sys.stdout,
            format=format_str,
            level=level,
            colorize=True,
        )
    
    # File output
    if log_file:
        logger.add(
            log_file,
            format=format_str,
            level=level,
            rotation="10 MB",
            retention="7 days",
            compression="gz",
        )
    
    logger.info(f"Logging configured: level={level}, json={json_output}")


def get_logger(name: str):
    """Get a logger instance with context.
    
    Args:
        name: Logger name (typically __name__)
    
    Returns:
        Logger instance with bound context
    """
    return logger.bind(module=name)
