"""GitHub Trending MCP Server.

A Model Context Protocol (MCP) server that provides tools for fetching and filtering
GitHub trending repositories based on keywords and various criteria.
"""

__version__ = "1.0.0"

from .server import serve, main

__all__ = ["serve", "main", "__version__"]
