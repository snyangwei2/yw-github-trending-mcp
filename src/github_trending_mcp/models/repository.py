"""Data models for GitHub trending repositories."""

from pydantic import BaseModel, Field
from typing import Optional, List


class TrendingRepository(BaseModel):
    """Model representing a trending GitHub repository."""

    name: str = Field(..., description="Repository full name (owner/repo)")
    url: str = Field(..., description="Repository URL")
    description: Optional[str] = Field(None, description="Repository description")
    language: Optional[str] = Field(None, description="Primary programming language")
    stars: int = Field(default=0, description="Current star count")
    forks: int = Field(default=0, description="Current fork count")
    stars_today: Optional[int] = Field(None, description="Stars gained in current period")
    built_by: List[str] = Field(default_factory=list, description="List of contributors")


class FilteredResult(BaseModel):
    """Model representing filtered repository search results."""

    repositories: List[TrendingRepository] = Field(..., description="List of matched repositories")
    total_found: int = Field(..., description="Count of repositories found")
    filters_applied: dict = Field(..., description="Dictionary of filters that were used")
    match_details: dict = Field(..., description="Details about which repos matched which keywords")
