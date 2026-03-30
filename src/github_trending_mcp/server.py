"""MCP server for GitHub Trending repositories with keyword filtering."""

import asyncio
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .services.github_scraper import GitHubScraperService
from .transformers.filter import RepositoryFilter
from .models.repository import FilteredResult
from .utils.logger import logger

DEFAULT_KEYWORDS = ["mcp", "model context protocol", "skill"]


def format_result(result: FilteredResult, keywords: list[str]) -> str:
    """
    Format a FilteredResult as readable markdown.

    Args:
        result: The filtered result containing matched repositories and details.
        keywords: The keywords that were used for filtering.

    Returns:
        A markdown-formatted string describing the results.
    """
    keywords_str = ", ".join(keywords)

    if result.total_found == 0:
        return (
            "# GitHub Trending Repositories\n\n"
            f"No repositories found matching keywords: {keywords_str}\n"
        )

    lines = [
        "# GitHub Trending Repositories",
        "",
        f"Found {result.total_found} repositories matching keywords: {keywords_str}",
        "",
    ]

    for i, repo in enumerate(result.repositories, start=1):
        lines.append(f"## {i}. {repo.name}")
        lines.append(f"**URL:** {repo.url}")

        if repo.description:
            lines.append(f"**Description:** {repo.description}")
        else:
            lines.append("**Description:** _No description provided_")

        if repo.language:
            lines.append(f"**Language:** {repo.language}")

        stars_str = f"{repo.stars:,}"
        if repo.stars_today is not None:
            stars_str += f" (+{repo.stars_today:,} today)"
        lines.append(f"**Stars:** {stars_str}")
        lines.append(f"**Forks:** {repo.forks:,}")

        # Add match details if available
        details = result.match_details.get(repo.name)
        if details:
            matched_kw = details.get("matched_keywords", [])
            locations = details.get("match_locations", {})
            if matched_kw:
                lines.append(f"**Matched Keywords:** {', '.join(matched_kw)}")
                for kw in matched_kw:
                    locs = locations.get(kw, [])
                    if locs:
                        lines.append(f"  - '{kw}' found in: {', '.join(locs)}")

        lines.append("")  # blank line between repos

    return "\n".join(lines)


async def serve() -> None:
    """
    Start the MCP server with the get_trending_repos tool.

    Sets up the server, registers tool listing and calling handlers,
    and runs via stdio transport.
    """
    server = Server("yw-github-trending-mcp")
    scraper = GitHubScraperService()

    logger.info("Initializing yw-github-trending-mcp server")

    @server.list_tools()
    async def list_tools() -> list[Tool]:
        """Return the list of available tools."""
        return [
            Tool(
                name="get_trending_repos",
                description=(
                    "Get trending GitHub repositories filtered by keywords. "
                    "Scrapes the GitHub Trending page and filters results based "
                    "on keyword matches in repository names and descriptions."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "keywords": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": (
                                "Keywords to search for in repository names and descriptions. "
                                "Default: ['mcp', 'model context protocol', 'skill']"
                            ),
                        },
                        "language": {
                            "type": "string",
                            "description": (
                                "Filter by programming language "
                                "(e.g., 'python', 'typescript', 'rust'). Optional."
                            ),
                        },
                        "since": {
                            "type": "string",
                            "enum": ["daily", "weekly", "monthly"],
                            "description": (
                                "Time period for trending repos. Default: 'daily'"
                            ),
                        },
                        "spoken_language": {
                            "type": "string",
                            "description": (
                                "Filter by human language "
                                "(e.g., 'en', 'zh', 'ja'). Optional."
                            ),
                        },
                    },
                },
            )
        ]

    @server.call_tool()
    async def call_tool(name: str, arguments: dict[str, Any] | None) -> list[TextContent]:
        """
        Handle tool invocations.

        Args:
            name: The tool name to execute.
            arguments: Dictionary of tool arguments.

        Returns:
            List containing a single TextContent with formatted markdown results.
        """
        if name != "get_trending_repos":
            logger.error("Unknown tool requested: %s", name)
            return [
                TextContent(
                    type="text",
                    text=f"Error: Unknown tool '{name}'",
                )
            ]

        args = arguments or {}
        keywords = args.get("keywords", DEFAULT_KEYWORDS)
        language = args.get("language")
        since = args.get("since", "daily")
        spoken_language = args.get("spoken_language")

        logger.info(
            "get_trending_repos called with keywords=%s, language=%s, since=%s, "
            "spoken_language=%s",
            keywords,
            language,
            since,
            spoken_language,
        )

        try:
            # Fetch trending repositories
            repositories = scraper.fetch_trending(
                language=language,
                since=since,
                spoken_language=spoken_language,
            )
            logger.info("Fetched %d trending repositories", len(repositories))

            # Filter by keywords
            repo_filter = RepositoryFilter(keywords=keywords)
            result = repo_filter.filter_repositories(repositories)
            logger.info(
                "Filter matched %d/%d repositories",
                result.total_found,
                len(repositories),
            )

            # Format as markdown
            text = format_result(result, keywords)

        except Exception as e:
            logger.error("Error in get_trending_repos: %s", str(e), exc_info=True)
            text = (
                "# GitHub Trending Repositories\n\n"
                f"An error occurred while fetching trending repositories: {e}\n\n"
                "Please try again later."
            )

        return [TextContent(type="text", text=text)]

    logger.info("Server ready, starting stdio transport")

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


def main() -> None:
    """CLI entry point for the MCP server."""
    asyncio.run(serve())


if __name__ == "__main__":
    main()
