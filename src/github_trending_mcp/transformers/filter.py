"""Repository filtering and keyword matching engine."""

from typing import List, Set, Dict
from ..models.repository import TrendingRepository, FilteredResult
from ..utils.logger import logger


class RepositoryFilter:
    """
    Filter repositories based on keyword matching.

    This is the core differentiator of the MCP server, providing flexible
    keyword-based filtering of trending repositories. Supports case-sensitive
    and case-insensitive matching across repository names and descriptions.

    Attributes:
        keywords: List of keywords to match against repositories
        case_sensitive: Whether matching should be case-sensitive

    Example:
        >>> filter = RepositoryFilter(keywords=["rust", "web"], case_sensitive=False)
        >>> result = filter.filter_repositories(repositories)
        >>> print(f"Found {result.total_found} matching repositories")
    """

    def __init__(self, keywords: List[str], case_sensitive: bool = False):
        """
        Initialize the repository filter.

        Args:
            keywords: List of keywords to search for in repositories
            case_sensitive: If True, perform case-sensitive matching. Default is False.

        Raises:
            ValueError: If keywords list is empty
        """
        if not keywords:
            logger.warning("RepositoryFilter initialized with empty keywords list")
            raise ValueError("Keywords list cannot be empty")

        self.case_sensitive = case_sensitive
        self.keywords = keywords if case_sensitive else [k.lower() for k in keywords]

        logger.info(
            f"RepositoryFilter initialized with {len(self.keywords)} keywords, "
            f"case_sensitive={case_sensitive}"
        )
        logger.debug(f"Keywords: {self.keywords}")

    def filter_repositories(self, repositories: List[TrendingRepository]) -> FilteredResult:
        """
        Filter repositories based on keyword matches.

        This is the main public method that processes a list of repositories
        and returns only those matching at least one keyword. Returns detailed
        information about which keywords matched and where they were found.

        Args:
            repositories: List of TrendingRepository objects to filter

        Returns:
            FilteredResult containing:
                - repositories: List of matched repositories
                - total_found: Count of matched repositories
                - filters_applied: Dict with keywords and case_sensitive settings
                - match_details: Dict mapping repo names to match information

        Example:
            >>> result = filter.filter_repositories(repos)
            >>> for repo in result.repositories:
            ...     details = result.match_details[repo.name]
            ...     print(f"{repo.name} matched: {details['matched_keywords']}")
        """
        if not repositories:
            logger.info("No repositories to filter")
            return FilteredResult(
                repositories=[],
                total_found=0,
                filters_applied={
                    "keywords": self.keywords,
                    "case_sensitive": self.case_sensitive
                },
                match_details={}
            )

        logger.info(f"Filtering {len(repositories)} repositories")

        matched_repos = []
        match_details = {}

        for repo in repositories:
            matches = self._check_matches(repo)
            if matches:
                matched_repos.append(repo)
                match_details[repo.name] = {
                    "matched_keywords": sorted(list(matches)),
                    "match_locations": self._get_match_locations(repo, matches)
                }
                logger.debug(
                    f"Repository '{repo.name}' matched keywords: {matches}"
                )

        logger.info(
            f"Filtering complete: {len(matched_repos)}/{len(repositories)} repositories matched"
        )

        return FilteredResult(
            repositories=matched_repos,
            total_found=len(matched_repos),
            filters_applied={
                "keywords": self.keywords,
                "case_sensitive": self.case_sensitive
            },
            match_details=match_details
        )

    def _check_matches(self, repo: TrendingRepository) -> Set[str]:
        """
        Check which keywords match a given repository.

        Searches for keywords in both the repository name and description.
        Returns all keywords that were found in either location.

        Args:
            repo: TrendingRepository object to check for matches

        Returns:
            Set of matched keywords (empty set if no matches)
        """
        searchable_text = self._get_searchable_text(repo)
        matches = set()

        for keyword in self.keywords:
            if keyword in searchable_text:
                matches.add(keyword)

        return matches

    def _get_searchable_text(self, repo: TrendingRepository) -> str:
        """
        Combine repository name and description into searchable text.

        Handles None descriptions gracefully by treating them as empty strings.
        Applies case transformation based on case_sensitive setting.

        Args:
            repo: TrendingRepository object to extract text from

        Returns:
            Combined searchable text string
        """
        # Handle None description
        description = repo.description if repo.description else ""

        # Combine name and description with space separator
        combined = f"{repo.name} {description}"

        # Apply case transformation if not case-sensitive
        if not self.case_sensitive:
            combined = combined.lower()

        return combined

    def _get_match_locations(
        self,
        repo: TrendingRepository,
        matches: Set[str]
    ) -> Dict[str, List[str]]:
        """
        Determine where each matched keyword was found.

        For each matched keyword, checks whether it appeared in the repository
        name, description, or both. This helps users understand why a repository
        was matched.

        Args:
            repo: TrendingRepository object that was matched
            matches: Set of keywords that matched this repository

        Returns:
            Dict mapping each keyword to list of locations where it was found
            Locations are "name" and/or "description"

        Example:
            >>> locations = filter._get_match_locations(repo, {"rust", "web"})
            >>> # Returns: {"rust": ["name"], "web": ["name", "description"]}
        """
        match_locations = {}

        # Prepare name and description for searching
        name = repo.name if self.case_sensitive else repo.name.lower()
        description = ""
        if repo.description:
            description = (
                repo.description if self.case_sensitive
                else repo.description.lower()
            )

        for keyword in matches:
            locations = []

            # Check if keyword is in name
            if keyword in name:
                locations.append("name")

            # Check if keyword is in description
            if description and keyword in description:
                locations.append("description")

            match_locations[keyword] = locations

        return match_locations
