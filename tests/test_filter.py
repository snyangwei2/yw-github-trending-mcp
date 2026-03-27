"""Comprehensive tests for RepositoryFilter and keyword matching engine."""

import pytest
from github_trending_mcp.models.repository import TrendingRepository, FilteredResult
from github_trending_mcp.transformers.filter import RepositoryFilter


class TestRepositoryFilterInitialization:
    """Test suite for RepositoryFilter initialization."""

    def test_valid_initialization_single_keyword(self):
        """Test filter initialization with a single keyword."""
        filter_engine = RepositoryFilter(keywords=["mcp"])
        assert filter_engine.keywords == ["mcp"]
        assert filter_engine.case_sensitive is False

    def test_valid_initialization_multiple_keywords(self):
        """Test filter initialization with multiple keywords."""
        filter_engine = RepositoryFilter(keywords=["mcp", "rust", "python"])
        assert filter_engine.keywords == ["mcp", "rust", "python"]
        assert filter_engine.case_sensitive is False

    def test_initialization_case_sensitive_enabled(self):
        """Test filter initialization with case-sensitive matching enabled."""
        filter_engine = RepositoryFilter(keywords=["MCP", "Rust"], case_sensitive=True)
        assert filter_engine.keywords == ["MCP", "Rust"]
        assert filter_engine.case_sensitive is True

    def test_initialization_case_insensitive_normalizes_keywords(self):
        """Test that case-insensitive mode normalizes keywords to lowercase."""
        filter_engine = RepositoryFilter(keywords=["MCP", "RuSt", "PYTHON"], case_sensitive=False)
        assert filter_engine.keywords == ["mcp", "rust", "python"]
        assert filter_engine.case_sensitive is False

    def test_initialization_empty_keywords_raises_error(self):
        """Test that empty keywords list raises ValueError."""
        with pytest.raises(ValueError, match="Keywords list cannot be empty"):
            RepositoryFilter(keywords=[])

    def test_initialization_default_case_sensitive(self):
        """Test that case_sensitive defaults to False."""
        filter_engine = RepositoryFilter(keywords=["test"])
        assert filter_engine.case_sensitive is False


class TestBasicFiltering:
    """Test suite for basic repository filtering functionality."""

    def test_match_single_keyword_in_name(self):
        """Test matching a single keyword found in repository name."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="A server application"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        assert result.repositories[0].name == "owner/mcp-server"
        assert "mcp" in result.match_details["owner/mcp-server"]["matched_keywords"]

    def test_match_single_keyword_in_description(self):
        """Test matching a single keyword found in repository description."""
        repos = [
            TrendingRepository(
                name="owner/awesome-project",
                url="https://github.com/owner/awesome-project",
                description="An MCP implementation for various tools"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        assert result.repositories[0].name == "owner/awesome-project"
        assert "mcp" in result.match_details["owner/awesome-project"]["matched_keywords"]

    def test_match_multiple_keywords(self):
        """Test matching repository with multiple keywords."""
        repos = [
            TrendingRepository(
                name="owner/rust-web-server",
                url="https://github.com/owner/rust-web-server",
                description="A web server built in Rust"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        matched_keywords = result.match_details["owner/rust-web-server"]["matched_keywords"]
        assert "rust" in matched_keywords
        assert "web" in matched_keywords
        assert len(matched_keywords) == 2

    def test_no_matches_returns_empty_result(self):
        """Test that repositories with no keyword matches return empty result."""
        repos = [
            TrendingRepository(
                name="owner/python-app",
                url="https://github.com/owner/python-app",
                description="A Python application"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "go"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 0
        assert len(result.repositories) == 0
        assert result.match_details == {}

    def test_multiple_repositories_some_matching(self):
        """Test filtering multiple repositories where only some match."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="An MCP server"
            ),
            TrendingRepository(
                name="owner/python-app",
                url="https://github.com/owner/python-app",
                description="A Python application"
            ),
            TrendingRepository(
                name="owner/mcp-client",
                url="https://github.com/owner/mcp-client",
                description="MCP client library"
            ),
            TrendingRepository(
                name="owner/rust-tool",
                url="https://github.com/owner/rust-tool",
                description="A tool written in Rust"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 2
        assert len(result.repositories) == 2
        repo_names = [repo.name for repo in result.repositories]
        assert "owner/mcp-server" in repo_names
        assert "owner/mcp-client" in repo_names
        assert "owner/python-app" not in repo_names
        assert "owner/rust-tool" not in repo_names

    def test_multiple_repositories_all_matching(self):
        """Test filtering where all repositories match."""
        repos = [
            TrendingRepository(
                name="owner/rust-web",
                url="https://github.com/owner/rust-web",
                description="Web framework"
            ),
            TrendingRepository(
                name="owner/python-web",
                url="https://github.com/owner/python-web",
                description="Web server"
            ),
            TrendingRepository(
                name="owner/web-tools",
                url="https://github.com/owner/web-tools",
                description="Tools for web development"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["web"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 3
        assert len(result.repositories) == 3

    def test_empty_repository_list(self):
        """Test filtering with an empty repository list."""
        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories([])

        assert result.total_found == 0
        assert len(result.repositories) == 0
        assert result.match_details == {}
        assert result.filters_applied["keywords"] == ["mcp"]


class TestCaseSensitivity:
    """Test suite for case-sensitive and case-insensitive matching."""

    def test_case_insensitive_uppercase_keyword_matches_lowercase_text(self):
        """Test case-insensitive matching: uppercase keyword matches lowercase text."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="A server for mcp protocol"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP"], case_sensitive=False)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_case_insensitive_lowercase_keyword_matches_uppercase_text(self):
        """Test case-insensitive matching: lowercase keyword matches uppercase text."""
        repos = [
            TrendingRepository(
                name="owner/MCP-SERVER",
                url="https://github.com/owner/MCP-SERVER",
                description="An MCP implementation"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"], case_sensitive=False)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_case_insensitive_mixed_case_matches(self):
        """Test case-insensitive matching with mixed case in both keyword and text."""
        repos = [
            TrendingRepository(
                name="owner/McP-SeRvEr",
                url="https://github.com/owner/McP-SeRvEr",
                description="mCp protocol implementation"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP"], case_sensitive=False)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_case_sensitive_exact_match_required(self):
        """Test case-sensitive matching requires exact case match."""
        repos = [
            TrendingRepository(
                name="owner/MCP-server",
                url="https://github.com/owner/MCP-server",
                description="A server"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP"], case_sensitive=True)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_case_sensitive_no_match_different_case(self):
        """Test case-sensitive matching fails when case differs."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="A mcp implementation"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP"], case_sensitive=True)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 0
        assert len(result.repositories) == 0

    def test_case_sensitive_lowercase_matches_lowercase(self):
        """Test case-sensitive matching with lowercase keyword and text."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="mcp protocol"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"], case_sensitive=True)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_case_sensitive_multiple_keywords_mixed_case(self):
        """Test case-sensitive matching with multiple keywords of different cases."""
        repos = [
            TrendingRepository(
                name="owner/MCP-rust-server",
                url="https://github.com/owner/MCP-rust-server",
                description="Server written in Rust using MCP protocol"
            )
        ]

        # Should match "MCP" and "Rust" but not "rust"
        filter_engine = RepositoryFilter(keywords=["MCP", "Rust"], case_sensitive=True)
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        matched_keywords = result.match_details["owner/MCP-rust-server"]["matched_keywords"]
        assert "MCP" in matched_keywords
        assert "Rust" in matched_keywords
        assert len(matched_keywords) == 2


class TestMatchLocations:
    """Test suite for match location detection."""

    def test_keyword_found_in_name_only(self):
        """Test detection of keyword in repository name only."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="A server application"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/mcp-server"]["match_locations"]
        assert "name" in match_locations["mcp"]
        assert "description" not in match_locations["mcp"]
        assert len(match_locations["mcp"]) == 1

    def test_keyword_found_in_description_only(self):
        """Test detection of keyword in repository description only."""
        repos = [
            TrendingRepository(
                name="owner/awesome-project",
                url="https://github.com/owner/awesome-project",
                description="An MCP protocol implementation"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/awesome-project"]["match_locations"]
        assert "description" in match_locations["mcp"]
        assert "name" not in match_locations["mcp"]
        assert len(match_locations["mcp"]) == 1

    def test_keyword_found_in_both_name_and_description(self):
        """Test detection of keyword in both name and description."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="MCP protocol implementation"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/mcp-server"]["match_locations"]
        assert "name" in match_locations["mcp"]
        assert "description" in match_locations["mcp"]
        assert len(match_locations["mcp"]) == 2

    def test_multiple_keywords_different_locations(self):
        """Test multiple keywords found in different locations."""
        repos = [
            TrendingRepository(
                name="owner/rust-project",
                url="https://github.com/owner/rust-project",
                description="A web framework for building APIs"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/rust-project"]["match_locations"]

        # "rust" should be in name only
        assert "name" in match_locations["rust"]
        assert "description" not in match_locations["rust"]

        # "web" should be in description only
        assert "description" in match_locations["web"]
        assert "name" not in match_locations["web"]

    def test_multiple_keywords_in_both_locations(self):
        """Test multiple keywords each found in both locations."""
        repos = [
            TrendingRepository(
                name="owner/rust-web-server",
                url="https://github.com/owner/rust-web-server",
                description="Web server implementation in Rust"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/rust-web-server"]["match_locations"]

        # Both keywords should be in both locations
        assert len(match_locations["rust"]) == 2
        assert "name" in match_locations["rust"]
        assert "description" in match_locations["rust"]

        assert len(match_locations["web"]) == 2
        assert "name" in match_locations["web"]
        assert "description" in match_locations["web"]


class TestEdgeCases:
    """Test suite for edge cases and boundary conditions."""

    def test_none_description_handled_gracefully(self):
        """Test that None description is handled without errors."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description=None
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        match_locations = result.match_details["owner/mcp-server"]["match_locations"]
        assert "name" in match_locations["mcp"]
        assert "description" not in match_locations["mcp"]

    def test_empty_string_description(self):
        """Test that empty string description is handled correctly."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description=""
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        match_locations = result.match_details["owner/mcp-server"]["match_locations"]
        assert "name" in match_locations["mcp"]
        assert "description" not in match_locations["mcp"]

    def test_keyword_at_start_of_text(self):
        """Test keyword matching at the start of text."""
        repos = [
            TrendingRepository(
                name="mcp-server/project",
                url="https://github.com/mcp-server/project",
                description="MCP is a protocol for communication"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_keyword_at_end_of_text(self):
        """Test keyword matching at the end of text."""
        repos = [
            TrendingRepository(
                name="project/server-mcp",
                url="https://github.com/project/server-mcp",
                description="A protocol implementation for MCP"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_keyword_in_middle_of_text(self):
        """Test keyword matching in the middle of text."""
        repos = [
            TrendingRepository(
                name="project/awesome-mcp-implementation",
                url="https://github.com/project/awesome-mcp-implementation",
                description="This is an MCP protocol server"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_partial_word_matching(self):
        """Test that partial word matching works (substring matching)."""
        repos = [
            TrendingRepository(
                name="owner/skilled-worker",
                url="https://github.com/owner/skilled-worker",
                description="A project about skills"
            )
        ]

        # "skill" should match "skilled" and "skills"
        filter_engine = RepositoryFilter(keywords=["skill"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1
        match_locations = result.match_details["owner/skilled-worker"]["match_locations"]
        assert len(match_locations["skill"]) == 2  # Found in both name and description

    def test_special_characters_in_repository_name(self):
        """Test filtering with special characters in repository names."""
        repos = [
            TrendingRepository(
                name="owner/project-mcp-v2.0",
                url="https://github.com/owner/project-mcp-v2.0",
                description="Version 2.0 of the project"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_unicode_characters_in_description(self):
        """Test filtering with Unicode characters in description."""
        repos = [
            TrendingRepository(
                name="owner/international-mcp",
                url="https://github.com/owner/international-mcp",
                description="MCP protocol implementation with 中文 support and émojis 🚀"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_very_long_description(self):
        """Test filtering with very long description."""
        long_description = "This is a very long description " * 100 + "with MCP protocol at the end"
        repos = [
            TrendingRepository(
                name="owner/project",
                url="https://github.com/owner/project",
                description=long_description
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_single_character_keyword(self):
        """Test filtering with single character keyword."""
        repos = [
            TrendingRepository(
                name="owner/c-compiler",
                url="https://github.com/owner/c-compiler",
                description="A compiler for C language"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["c"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1

    def test_whitespace_handling(self):
        """Test that whitespace in descriptions doesn't affect matching."""
        repos = [
            TrendingRepository(
                name="owner/project",
                url="https://github.com/owner/project",
                description="  MCP  protocol  with  extra  spaces  "
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert len(result.repositories) == 1


class TestFilteredResultValidation:
    """Test suite for validating FilteredResult output structure."""

    def test_total_found_matches_repository_count(self):
        """Test that total_found matches the count of repositories."""
        repos = [
            TrendingRepository(name=f"owner/mcp-{i}", url=f"https://github.com/owner/mcp-{i}", description="MCP")
            for i in range(5)
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == len(result.repositories)
        assert result.total_found == 5

    def test_filters_applied_contains_keywords(self):
        """Test that filters_applied contains the correct keywords."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="Server"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp", "rust"])
        result = filter_engine.filter_repositories(repos)

        assert "keywords" in result.filters_applied
        assert result.filters_applied["keywords"] == ["mcp", "rust"]

    def test_filters_applied_contains_case_sensitive_flag(self):
        """Test that filters_applied contains the case_sensitive setting."""
        repos = [
            TrendingRepository(
                name="owner/MCP-server",
                url="https://github.com/owner/MCP-server",
                description="Server"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP"], case_sensitive=True)
        result = filter_engine.filter_repositories(repos)

        assert "case_sensitive" in result.filters_applied
        assert result.filters_applied["case_sensitive"] is True

    def test_match_details_has_entries_for_all_matched_repos(self):
        """Test that match_details has entries for all matched repositories."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="Server"
            ),
            TrendingRepository(
                name="owner/mcp-client",
                url="https://github.com/owner/mcp-client",
                description="Client"
            ),
            TrendingRepository(
                name="owner/other-project",
                url="https://github.com/owner/other-project",
                description="Other"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        assert len(result.match_details) == 2
        assert "owner/mcp-server" in result.match_details
        assert "owner/mcp-client" in result.match_details
        assert "owner/other-project" not in result.match_details

    def test_matched_keywords_list_is_accurate(self):
        """Test that matched_keywords list contains correct keywords."""
        repos = [
            TrendingRepository(
                name="owner/rust-web-mcp",
                url="https://github.com/owner/rust-web-mcp",
                description="A web server using MCP in Rust"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web", "mcp", "python"])
        result = filter_engine.filter_repositories(repos)

        matched_keywords = result.match_details["owner/rust-web-mcp"]["matched_keywords"]
        assert "rust" in matched_keywords
        assert "web" in matched_keywords
        assert "mcp" in matched_keywords
        assert "python" not in matched_keywords
        assert len(matched_keywords) == 3

    def test_matched_keywords_are_sorted(self):
        """Test that matched keywords are returned in sorted order."""
        repos = [
            TrendingRepository(
                name="owner/project",
                url="https://github.com/owner/project",
                description="web rust mcp python"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web", "mcp", "python"])
        result = filter_engine.filter_repositories(repos)

        matched_keywords = result.match_details["owner/project"]["matched_keywords"]
        assert matched_keywords == sorted(matched_keywords)

    def test_match_locations_dict_is_accurate(self):
        """Test that match_locations dict contains accurate location information."""
        repos = [
            TrendingRepository(
                name="owner/rust-server",
                url="https://github.com/owner/rust-server",
                description="A web framework"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "web"])
        result = filter_engine.filter_repositories(repos)

        match_locations = result.match_details["owner/rust-server"]["match_locations"]

        assert "rust" in match_locations
        assert "web" in match_locations
        assert "name" in match_locations["rust"]
        assert "description" in match_locations["web"]

    def test_empty_result_has_correct_structure(self):
        """Test that empty FilteredResult has correct structure."""
        repos = [
            TrendingRepository(
                name="owner/python-app",
                url="https://github.com/owner/python-app",
                description="Python application"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 0
        assert result.repositories == []
        assert result.match_details == {}
        assert "keywords" in result.filters_applied
        assert "case_sensitive" in result.filters_applied


class TestComplexScenarios:
    """Test suite for complex filtering scenarios."""

    def test_large_repository_list(self):
        """Test filtering a large list of repositories."""
        repos = [
            TrendingRepository(
                name=f"owner/repo-{i}",
                url=f"https://github.com/owner/repo-{i}",
                description=f"Repository {i} with mcp" if i % 3 == 0 else f"Repository {i}"
            )
            for i in range(100)
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        expected_matches = len([i for i in range(100) if i % 3 == 0])
        assert result.total_found == expected_matches
        assert len(result.repositories) == expected_matches

    def test_multiple_keywords_varying_matches(self):
        """Test multiple keywords where different repos match different keywords."""
        repos = [
            TrendingRepository(
                name="owner/rust-app",
                url="https://github.com/owner/rust-app",
                description="A Rust application"
            ),
            TrendingRepository(
                name="owner/python-tool",
                url="https://github.com/owner/python-tool",
                description="A Python tool"
            ),
            TrendingRepository(
                name="owner/web-framework",
                url="https://github.com/owner/web-framework",
                description="Web framework"
            ),
            TrendingRepository(
                name="owner/rust-web",
                url="https://github.com/owner/rust-web",
                description="Rust web framework"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["rust", "python", "web"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 4

        # Check individual matches
        assert "rust" in result.match_details["owner/rust-app"]["matched_keywords"]
        assert "python" in result.match_details["owner/python-tool"]["matched_keywords"]
        assert "web" in result.match_details["owner/web-framework"]["matched_keywords"]

        rust_web_keywords = result.match_details["owner/rust-web"]["matched_keywords"]
        assert "rust" in rust_web_keywords
        assert "web" in rust_web_keywords

    def test_all_fields_populated_repository(self):
        """Test filtering with repository having all fields populated."""
        repos = [
            TrendingRepository(
                name="facebook/react",
                url="https://github.com/facebook/react",
                description="A JavaScript library for building user interfaces",
                language="JavaScript",
                stars=250000,
                forks=50000,
                stars_today=150,
                built_by=["gaearon", "sophiebits"]
            )
        ]

        filter_engine = RepositoryFilter(keywords=["javascript"])
        result = filter_engine.filter_repositories(repos)

        assert result.total_found == 1
        assert result.repositories[0].name == "facebook/react"
        assert result.repositories[0].stars == 250000
        assert result.repositories[0].language == "JavaScript"

    def test_filtering_preserves_repository_data(self):
        """Test that filtering preserves all repository data fields."""
        repos = [
            TrendingRepository(
                name="owner/mcp-server",
                url="https://github.com/owner/mcp-server",
                description="MCP server implementation",
                language="Rust",
                stars=1000,
                forks=100,
                stars_today=50,
                built_by=["user1", "user2"]
            )
        ]

        filter_engine = RepositoryFilter(keywords=["mcp"])
        result = filter_engine.filter_repositories(repos)

        filtered_repo = result.repositories[0]
        assert filtered_repo.name == "owner/mcp-server"
        assert filtered_repo.url == "https://github.com/owner/mcp-server"
        assert filtered_repo.description == "MCP server implementation"
        assert filtered_repo.language == "Rust"
        assert filtered_repo.stars == 1000
        assert filtered_repo.forks == 100
        assert filtered_repo.stars_today == 50
        assert filtered_repo.built_by == ["user1", "user2"]

    def test_case_sensitive_filters_applied_normalization(self):
        """Test that case-insensitive mode shows normalized keywords in filters_applied."""
        repos = [
            TrendingRepository(
                name="owner/project",
                url="https://github.com/owner/project",
                description="Project"
            )
        ]

        filter_engine = RepositoryFilter(keywords=["MCP", "RuSt", "WEB"], case_sensitive=False)
        result = filter_engine.filter_repositories(repos)

        # Keywords should be normalized in filters_applied
        assert result.filters_applied["keywords"] == ["mcp", "rust", "web"]
