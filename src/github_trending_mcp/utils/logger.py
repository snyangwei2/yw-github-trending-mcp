"""Simple logging utility for the GitHub Trending MCP server."""

import logging
import sys

# Create a logger instance
logger = logging.getLogger("github_trending_mcp")
logger.setLevel(logging.INFO)

# Create console handler with stderr output
handler = logging.StreamHandler(sys.stderr)
handler.setLevel(logging.INFO)

# Create formatter
formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
handler.setFormatter(formatter)

# Add handler to logger
if not logger.handlers:
    logger.addHandler(handler)

__all__ = ["logger"]
