"""Logging utility for the MCP learning project."""

import logging
from rich.logging import RichHandler
from rich.console import Console

console = Console()


def setup_logger(name: str, level: str = "INFO") -> logging.Logger:
    """
    Set up a logger with rich formatting.
    
    Args:
        name: Logger name
        level: Logging level (DEBUG, INFO, WARNING, ERROR)
    
    Returns:
        Configured logger instance
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Remove existing handlers
    logger.handlers.clear()
    
    # Add rich handler
    handler = RichHandler(
        console=console,
        rich_tracebacks=True,
        tracebacks_show_locals=True,
    )
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)
    
    return logger


# Default logger
logger = setup_logger("mcp-learning")
