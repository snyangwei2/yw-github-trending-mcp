"""Services for fetching data from external sources.

This module contains service classes for interacting with external APIs
and data sources, such as the GitHub trending page scraper.
"""

from .github_scraper import GitHubScraperService

__all__ = ["GitHubScraperService"]
