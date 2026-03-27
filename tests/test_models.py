"""Comprehensive tests for TrendingRepository and FilteredResult models."""

import pytest
from pydantic import ValidationError
from github_trending_mcp.models.repository import TrendingRepository, FilteredResult


class TestTrendingRepository:
    """Test suite for TrendingRepository model."""

    def test_valid_instantiation_minimal_fields(self):
        """Test creating a repository with only required fields."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo"
        )
        assert repo.name == "owner/repo"
        assert repo.url == "https://github.com/owner/repo"
        assert repo.description is None
        assert repo.language is None
        assert repo.stars == 0
        assert repo.forks == 0
        assert repo.stars_today is None
        assert repo.built_by == []

    def test_valid_instantiation_all_fields(self):
        """Test creating a repository with all fields populated."""
        repo = TrendingRepository(
            name="facebook/react",
            url="https://github.com/facebook/react",
            description="A JavaScript library for building user interfaces",
            language="JavaScript",
            stars=250000,
            forks=50000,
            stars_today=150,
            built_by=["gaearon", "sophiebits", "acdlite"]
        )
        assert repo.name == "facebook/react"
        assert repo.url == "https://github.com/facebook/react"
        assert repo.description == "A JavaScript library for building user interfaces"
        assert repo.language == "JavaScript"
        assert repo.stars == 250000
        assert repo.forks == 50000
        assert repo.stars_today == 150
        assert repo.built_by == ["gaearon", "sophiebits", "acdlite"]

    def test_default_values(self):
        """Test that default values are correctly applied."""
        repo = TrendingRepository(name="test/repo", url="https://test.com")
        assert repo.stars == 0
        assert repo.forks == 0
        assert repo.built_by == []
        assert repo.description is None
        assert repo.language is None
        assert repo.stars_today is None

    def test_missing_required_name(self):
        """Test that missing name field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(url="https://github.com/owner/repo")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("name",) for error in errors)
        assert any(error["type"] == "missing" for error in errors)

    def test_missing_required_url(self):
        """Test that missing url field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(name="owner/repo")

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("url",) for error in errors)
        assert any(error["type"] == "missing" for error in errors)

    def test_invalid_name_type(self):
        """Test that wrong type for name raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(
                name=12345,
                url="https://github.com/owner/repo"
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("name",) for error in errors)

    def test_invalid_url_type(self):
        """Test that wrong type for url raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(
                name="owner/repo",
                url=12345
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("url",) for error in errors)

    def test_invalid_stars_type(self):
        """Test that wrong type for stars raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(
                name="owner/repo",
                url="https://github.com/owner/repo",
                stars="not a number"
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("stars",) for error in errors)

    def test_invalid_forks_type(self):
        """Test that wrong type for forks raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(
                name="owner/repo",
                url="https://github.com/owner/repo",
                forks="not a number"
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("forks",) for error in errors)

    def test_invalid_built_by_type(self):
        """Test that wrong type for built_by raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            TrendingRepository(
                name="owner/repo",
                url="https://github.com/owner/repo",
                built_by="not a list"
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("built_by",) for error in errors)

    def test_none_description(self):
        """Test that None is acceptable for optional description field."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            description=None
        )
        assert repo.description is None

    def test_none_language(self):
        """Test that None is acceptable for optional language field."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            language=None
        )
        assert repo.language is None

    def test_none_stars_today(self):
        """Test that None is acceptable for optional stars_today field."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            stars_today=None
        )
        assert repo.stars_today is None

    def test_empty_built_by_list(self):
        """Test that empty list is valid for built_by."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            built_by=[]
        )
        assert repo.built_by == []

    def test_zero_stars_and_forks(self):
        """Test that zero values are valid for stars and forks."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            stars=0,
            forks=0
        )
        assert repo.stars == 0
        assert repo.forks == 0

    def test_negative_stars(self):
        """Test that negative stars value is accepted (Pydantic doesn't enforce constraints without explicit validators)."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            stars=-1
        )
        assert repo.stars == -1

    def test_large_numbers(self):
        """Test handling of very large star and fork counts."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            stars=999999999,
            forks=888888888
        )
        assert repo.stars == 999999999
        assert repo.forks == 888888888

    def test_empty_string_values(self):
        """Test that empty strings are valid for string fields."""
        repo = TrendingRepository(
            name="",
            url="",
            description="",
            language=""
        )
        assert repo.name == ""
        assert repo.url == ""
        assert repo.description == ""
        assert repo.language == ""

    def test_model_serialization(self):
        """Test that model can be serialized to dict."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo",
            description="Test repo",
            language="Python",
            stars=100,
            forks=50,
            stars_today=10,
            built_by=["user1", "user2"]
        )
        repo_dict = repo.model_dump()
        assert repo_dict["name"] == "owner/repo"
        assert repo_dict["url"] == "https://github.com/owner/repo"
        assert repo_dict["description"] == "Test repo"
        assert repo_dict["language"] == "Python"
        assert repo_dict["stars"] == 100
        assert repo_dict["forks"] == 50
        assert repo_dict["stars_today"] == 10
        assert repo_dict["built_by"] == ["user1", "user2"]

    def test_model_json_serialization(self):
        """Test that model can be serialized to JSON."""
        repo = TrendingRepository(
            name="owner/repo",
            url="https://github.com/owner/repo"
        )
        json_str = repo.model_dump_json()
        assert '"name":"owner/repo"' in json_str
        assert '"url":"https://github.com/owner/repo"' in json_str


class TestFilteredResult:
    """Test suite for FilteredResult model."""

    def test_valid_instantiation_with_repositories(self):
        """Test creating a FilteredResult with multiple repositories."""
        repos = [
            TrendingRepository(name="repo1", url="https://github.com/repo1"),
            TrendingRepository(name="repo2", url="https://github.com/repo2"),
            TrendingRepository(name="repo3", url="https://github.com/repo3")
        ]
        result = FilteredResult(
            repositories=repos,
            total_found=3,
            filters_applied={"language": "Python"},
            match_details={"repo1": ["keyword1"], "repo2": ["keyword2"]}
        )
        assert len(result.repositories) == 3
        assert result.total_found == 3
        assert result.filters_applied == {"language": "Python"}
        assert result.match_details == {"repo1": ["keyword1"], "repo2": ["keyword2"]}

    def test_valid_instantiation_empty_repositories(self):
        """Test creating a FilteredResult with empty repository list."""
        result = FilteredResult(
            repositories=[],
            total_found=0,
            filters_applied={},
            match_details={}
        )
        assert result.repositories == []
        assert result.total_found == 0
        assert result.filters_applied == {}
        assert result.match_details == {}

    def test_nested_trending_repository_objects(self):
        """Test that nested TrendingRepository objects work correctly."""
        repo = TrendingRepository(
            name="facebook/react",
            url="https://github.com/facebook/react",
            description="A JavaScript library",
            language="JavaScript",
            stars=250000,
            forks=50000,
            stars_today=150,
            built_by=["user1", "user2"]
        )
        result = FilteredResult(
            repositories=[repo],
            total_found=1,
            filters_applied={"language": "JavaScript"},
            match_details={"facebook/react": ["ui", "library"]}
        )
        assert len(result.repositories) == 1
        assert result.repositories[0].name == "facebook/react"
        assert result.repositories[0].language == "JavaScript"
        assert result.repositories[0].stars == 250000

    def test_total_found_reflects_repository_count(self):
        """Test that total_found can differ from repository list length."""
        repos = [
            TrendingRepository(name="repo1", url="https://github.com/repo1"),
            TrendingRepository(name="repo2", url="https://github.com/repo2")
        ]
        result = FilteredResult(
            repositories=repos,
            total_found=5,
            filters_applied={},
            match_details={}
        )
        assert len(result.repositories) == 2
        assert result.total_found == 5

    def test_missing_required_repositories(self):
        """Test that missing repositories field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                total_found=0,
                filters_applied={},
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("repositories",) for error in errors)

    def test_missing_required_total_found(self):
        """Test that missing total_found field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                filters_applied={},
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("total_found",) for error in errors)

    def test_missing_required_filters_applied(self):
        """Test that missing filters_applied field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                total_found=0,
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("filters_applied",) for error in errors)

    def test_missing_required_match_details(self):
        """Test that missing match_details field raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                total_found=0,
                filters_applied={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("match_details",) for error in errors)

    def test_invalid_repositories_type(self):
        """Test that wrong type for repositories raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories="not a list",
                total_found=0,
                filters_applied={},
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("repositories",) for error in errors)

    def test_invalid_total_found_type(self):
        """Test that wrong type for total_found raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                total_found="not a number",
                filters_applied={},
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("total_found",) for error in errors)

    def test_invalid_filters_applied_type(self):
        """Test that wrong type for filters_applied raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                total_found=0,
                filters_applied="not a dict",
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("filters_applied",) for error in errors)

    def test_invalid_match_details_type(self):
        """Test that wrong type for match_details raises validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[],
                total_found=0,
                filters_applied={},
                match_details="not a dict"
            )

        errors = exc_info.value.errors()
        assert any(error["loc"] == ("match_details",) for error in errors)

    def test_complex_filters_applied_dict(self):
        """Test that complex nested dictionaries work for filters_applied."""
        result = FilteredResult(
            repositories=[],
            total_found=0,
            filters_applied={
                "language": "Python",
                "since": "daily",
                "keywords": ["ai", "ml"],
                "nested": {"key": "value"}
            },
            match_details={}
        )
        assert result.filters_applied["language"] == "Python"
        assert result.filters_applied["keywords"] == ["ai", "ml"]
        assert result.filters_applied["nested"]["key"] == "value"

    def test_complex_match_details_dict(self):
        """Test that complex nested dictionaries work for match_details."""
        result = FilteredResult(
            repositories=[],
            total_found=0,
            filters_applied={},
            match_details={
                "repo1": ["keyword1", "keyword2"],
                "repo2": {"matched": ["kw1"], "score": 0.95}
            }
        )
        assert result.match_details["repo1"] == ["keyword1", "keyword2"]
        assert result.match_details["repo2"]["score"] == 0.95

    def test_model_serialization(self):
        """Test that FilteredResult can be serialized to dict."""
        repos = [
            TrendingRepository(name="repo1", url="https://github.com/repo1")
        ]
        result = FilteredResult(
            repositories=repos,
            total_found=1,
            filters_applied={"language": "Python"},
            match_details={"repo1": ["test"]}
        )
        result_dict = result.model_dump()
        assert len(result_dict["repositories"]) == 1
        assert result_dict["total_found"] == 1
        assert result_dict["filters_applied"]["language"] == "Python"
        assert result_dict["match_details"]["repo1"] == ["test"]

    def test_model_json_serialization(self):
        """Test that FilteredResult can be serialized to JSON."""
        result = FilteredResult(
            repositories=[],
            total_found=0,
            filters_applied={},
            match_details={}
        )
        json_str = result.model_dump_json()
        assert '"repositories":[]' in json_str
        assert '"total_found":0' in json_str

    def test_invalid_repository_object_in_list(self):
        """Test that invalid objects in repositories list raise validation error."""
        with pytest.raises(ValidationError) as exc_info:
            FilteredResult(
                repositories=[{"invalid": "object"}],
                total_found=1,
                filters_applied={},
                match_details={}
            )

        errors = exc_info.value.errors()
        assert any("repositories" in str(error["loc"]) for error in errors)

    def test_zero_total_found_with_repositories(self):
        """Test edge case where total_found is 0 but repositories list is not empty."""
        repos = [
            TrendingRepository(name="repo1", url="https://github.com/repo1")
        ]
        result = FilteredResult(
            repositories=repos,
            total_found=0,
            filters_applied={},
            match_details={}
        )
        assert len(result.repositories) == 1
        assert result.total_found == 0
