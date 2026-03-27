"""Comprehensive tests for GitHubScraperService."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import requests
from github_trending_mcp.services.github_scraper import GitHubScraperService, BASE_URL
from github_trending_mcp.models.repository import TrendingRepository


# Mock HTML data matching GitHub's structure
MOCK_HTML_SINGLE_REPO = """
<html>
<body>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href="/facebook/react">facebook / react</a>
        </h2>
        <p class="col-9 color-fg-muted my-1 pr-4">A JavaScript library for building user interfaces</p>
        <span class="d-inline-block text-gray mr-3">
            <span itemprop="programmingLanguage">JavaScript</span>
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-star"></svg>
            250,000
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-repo-forked"></svg>
            50,000
        </span>
        <span class="d-inline-block float-sm-right">150 stars today</span>
        <span>Built by</span>
        <img class="avatar" alt="@gaearon" />
        <img class="avatar" alt="@sophiebits" />
    </article>
</body>
</html>
"""

MOCK_HTML_MULTIPLE_REPOS = """
<html>
<body>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href="/microsoft/vscode">microsoft / vscode</a>
        </h2>
        <p class="col-9 color-fg-muted my-1 pr-4">Visual Studio Code</p>
        <span class="d-inline-block text-gray mr-3">
            <span itemprop="programmingLanguage">TypeScript</span>
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-star"></svg>
            150k
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-repo-forked"></svg>
            25k
        </span>
    </article>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href="/python/cpython">python / cpython</a>
        </h2>
        <p class="col-9 color-fg-muted my-1 pr-4">The Python programming language</p>
        <span class="d-inline-block text-gray mr-3">
            <span itemprop="programmingLanguage">Python</span>
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-star"></svg>
            1.2m
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-repo-forked"></svg>
            500k
        </span>
        <span class="d-inline-block float-sm-right">1,234 stars today</span>
    </article>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href="/golang/go">golang / go</a>
        </h2>
        <span class="d-inline-block text-gray mr-3">
            <span itemprop="programmingLanguage">Go</span>
        </span>
        <span class="d-inline-block mr-3">
            <svg class="octicon-star"></svg>
            100000
        </span>
    </article>
</body>
</html>
"""

MOCK_HTML_EMPTY = """
<html>
<body>
    <div class="container">
        <h1>No trending repositories found</h1>
    </div>
</body>
</html>
"""

MOCK_HTML_MALFORMED = """
<html>
<body>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <!-- Missing link -->
        </h2>
    </article>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href=""><!-- Empty href --></a>
        </h2>
    </article>
    <article>
        <!-- Missing Box-row class -->
        <h2 class="h3">
            <a href="/test/repo">test / repo</a>
        </h2>
    </article>
</body>
</html>
"""

MOCK_HTML_MINIMAL_REPO = """
<html>
<body>
    <article class="Box-row">
        <h2 class="h3 lh-condensed">
            <a href="/owner/minimal-repo">owner / minimal-repo</a>
        </h2>
    </article>
</body>
</html>
"""


class TestGitHubScraperServiceInit:
    """Test suite for GitHubScraperService initialization."""

    def test_default_initialization(self):
        """Test scraper initializes with default timeout."""
        scraper = GitHubScraperService()
        assert scraper.timeout == 10
        assert scraper.session is not None
        assert 'User-Agent' in scraper.session.headers

    def test_custom_timeout(self):
        """Test scraper initializes with custom timeout."""
        scraper = GitHubScraperService(timeout=30)
        assert scraper.timeout == 30

    def test_session_has_user_agent(self):
        """Test session has proper user agent set."""
        scraper = GitHubScraperService()
        assert 'github-trending-mcp' in scraper.session.headers['User-Agent']


class TestBuildUrl:
    """Test suite for URL building functionality."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    def test_build_url_no_parameters(self):
        """Test URL building with default parameters includes since=daily."""
        url = self.scraper._build_url()
        assert url == f"{BASE_URL}?since=daily"

    def test_build_url_with_language(self):
        """Test URL building with language parameter (includes default since)."""
        url = self.scraper._build_url(language="python")
        assert url == f"{BASE_URL}?language=python&since=daily"

    def test_build_url_with_since(self):
        """Test URL building with since parameter."""
        url = self.scraper._build_url(since="weekly")
        assert url == f"{BASE_URL}?since=weekly"

    def test_build_url_with_spoken_language(self):
        """Test URL building with spoken language parameter (includes default since)."""
        url = self.scraper._build_url(spoken_language="en")
        assert url == f"{BASE_URL}?since=daily&spoken_language_code=en"

    def test_build_url_with_multiple_parameters(self):
        """Test URL building with multiple parameters."""
        url = self.scraper._build_url(
            language="javascript",
            since="monthly",
            spoken_language="zh"
        )
        assert "language=javascript" in url
        assert "since=monthly" in url
        assert "spoken_language_code=zh" in url
        assert url.startswith(BASE_URL + "?")

    def test_build_url_parameters_order(self):
        """Test that parameters are properly joined with ampersand."""
        url = self.scraper._build_url(language="rust", since="daily")
        parts = url.split("?")[1].split("&")
        assert len(parts) == 2
        assert "language=rust" in parts
        assert "since=daily" in parts


class TestParseCount:
    """Test suite for count parsing functionality."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    def test_parse_count_simple_number(self):
        """Test parsing simple integer."""
        assert self.scraper._parse_count("123") == 123

    def test_parse_count_with_commas(self):
        """Test parsing number with commas."""
        assert self.scraper._parse_count("1,234") == 1234
        assert self.scraper._parse_count("100,000") == 100000

    def test_parse_count_with_k_suffix(self):
        """Test parsing number with 'k' suffix."""
        assert self.scraper._parse_count("1k") == 1000
        assert self.scraper._parse_count("1.2k") == 1200
        assert self.scraper._parse_count("10.5k") == 10500

    def test_parse_count_with_m_suffix(self):
        """Test parsing number with 'm' suffix."""
        assert self.scraper._parse_count("1m") == 1000000
        assert self.scraper._parse_count("1.5m") == 1500000

    def test_parse_count_with_whitespace(self):
        """Test parsing number with whitespace."""
        assert self.scraper._parse_count("  123  ") == 123
        assert self.scraper._parse_count("  1.5k  ") == 1500

    def test_parse_count_empty_string(self):
        """Test parsing empty string returns 0."""
        assert self.scraper._parse_count("") == 0

    def test_parse_count_none(self):
        """Test parsing None returns 0."""
        assert self.scraper._parse_count(None) == 0

    def test_parse_count_invalid_text(self):
        """Test parsing invalid text returns 0."""
        assert self.scraper._parse_count("invalid") == 0
        assert self.scraper._parse_count("abc") == 0


class TestParseStarsToday:
    """Test suite for stars today parsing functionality."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    def test_parse_stars_today_simple(self):
        """Test parsing simple stars today format."""
        assert self.scraper._parse_stars_today("123 stars today") == 123

    def test_parse_stars_today_with_comma(self):
        """Test parsing stars today with comma."""
        assert self.scraper._parse_stars_today("1,234 stars today") == 1234

    def test_parse_stars_today_singular(self):
        """Test parsing single star."""
        assert self.scraper._parse_stars_today("1 star today") == 1

    def test_parse_stars_today_with_extra_text(self):
        """Test parsing with extra whitespace and text."""
        assert self.scraper._parse_stars_today("  456 stars today  ") == 456

    def test_parse_stars_today_empty_string(self):
        """Test parsing empty string returns None."""
        assert self.scraper._parse_stars_today("") is None

    def test_parse_stars_today_none(self):
        """Test parsing None returns None."""
        assert self.scraper._parse_stars_today(None) is None

    def test_parse_stars_today_no_number(self):
        """Test parsing text without number returns None."""
        assert self.scraper._parse_stars_today("no stars") is None


class TestParseHtml:
    """Test suite for HTML parsing functionality."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    def test_parse_html_single_repo(self):
        """Test parsing HTML with single repository."""
        repos = self.scraper._parse_html(MOCK_HTML_SINGLE_REPO)
        assert len(repos) == 1

        repo = repos[0]
        assert repo.name == "facebook/react"
        assert repo.url == "https://github.com/facebook/react"
        assert repo.description == "A JavaScript library for building user interfaces"
        assert repo.language == "JavaScript"
        assert repo.stars == 250000
        assert repo.forks == 50000
        assert repo.stars_today == 150
        assert "gaearon" in repo.built_by
        assert "sophiebits" in repo.built_by

    def test_parse_html_multiple_repos(self):
        """Test parsing HTML with multiple repositories."""
        repos = self.scraper._parse_html(MOCK_HTML_MULTIPLE_REPOS)
        assert len(repos) == 3

        # Check first repo
        assert repos[0].name == "microsoft/vscode"
        assert repos[0].language == "TypeScript"
        assert repos[0].stars == 150000

        # Check second repo
        assert repos[1].name == "python/cpython"
        assert repos[1].language == "Python"
        assert repos[1].stars == 1200000
        assert repos[1].stars_today == 1234

        # Check third repo
        assert repos[2].name == "golang/go"
        assert repos[2].language == "Go"

    def test_parse_html_empty(self):
        """Test parsing HTML with no repositories."""
        repos = self.scraper._parse_html(MOCK_HTML_EMPTY)
        assert len(repos) == 0
        assert repos == []

    def test_parse_html_malformed(self):
        """Test parsing malformed HTML gracefully handles errors."""
        repos = self.scraper._parse_html(MOCK_HTML_MALFORMED)
        # Should return empty list as all articles are invalid
        assert len(repos) == 0

    def test_parse_html_minimal_repo(self):
        """Test parsing repo with minimal data (only required fields)."""
        repos = self.scraper._parse_html(MOCK_HTML_MINIMAL_REPO)
        assert len(repos) == 1

        repo = repos[0]
        assert repo.name == "owner/minimal-repo"
        assert repo.url == "https://github.com/owner/minimal-repo"
        assert repo.description is None
        assert repo.language is None
        assert repo.stars == 0
        assert repo.forks == 0
        assert repo.stars_today is None
        assert repo.built_by == []

    def test_parse_html_invalid_html(self):
        """Test parsing completely invalid HTML."""
        repos = self.scraper._parse_html("<invalid>not html</invalid>")
        assert len(repos) == 0

    def test_parse_html_empty_string(self):
        """Test parsing empty string."""
        repos = self.scraper._parse_html("")
        assert len(repos) == 0


class TestExtractRepository:
    """Test suite for repository extraction from article elements."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    def test_extract_repository_returns_trending_repository(self):
        """Test that extraction returns TrendingRepository object."""
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(MOCK_HTML_SINGLE_REPO, 'html.parser')
        article = soup.find('article', class_='Box-row')

        repo = self.scraper._extract_repository(article)
        assert isinstance(repo, TrendingRepository)

    def test_extract_repository_handles_missing_h2(self):
        """Test extraction handles missing h2 element."""
        from bs4 import BeautifulSoup
        html = '<article class="Box-row"><div>No h2 here</div></article>'
        soup = BeautifulSoup(html, 'html.parser')
        article = soup.find('article')

        repo = self.scraper._extract_repository(article)
        assert repo is None

    def test_extract_repository_handles_missing_link(self):
        """Test extraction handles missing link in h2."""
        from bs4 import BeautifulSoup
        html = '<article class="Box-row"><h2 class="h3">No link</h2></article>'
        soup = BeautifulSoup(html, 'html.parser')
        article = soup.find('article')

        repo = self.scraper._extract_repository(article)
        assert repo is None

    def test_extract_repository_handles_empty_href(self):
        """Test extraction handles empty href attribute."""
        from bs4 import BeautifulSoup
        html = '<article class="Box-row"><h2 class="h3"><a href="">Empty</a></h2></article>'
        soup = BeautifulSoup(html, 'html.parser')
        article = soup.find('article')

        repo = self.scraper._extract_repository(article)
        assert repo is None


class TestFetchTrendingWithMock:
    """Test suite for fetch_trending with mocked HTTP requests."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_success(self, mock_get):
        """Test successful fetch and parse."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML_SINGLE_REPO
        mock_get.return_value = mock_response

        repos = self.scraper.fetch_trending()

        assert len(repos) == 1
        assert repos[0].name == "facebook/react"
        mock_get.assert_called_once()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_with_parameters(self, mock_get):
        """Test fetch with language and since parameters."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML_MULTIPLE_REPOS
        mock_get.return_value = mock_response

        repos = self.scraper.fetch_trending(language="python", since="weekly")

        assert len(repos) == 3
        # Verify URL was built correctly
        call_args = mock_get.call_args
        assert "language=python" in call_args[0][0]
        assert "since=weekly" in call_args[0][0]

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_empty_result(self, mock_get):
        """Test fetch returns empty list when no repos found."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML_EMPTY
        mock_get.return_value = mock_response

        repos = self.scraper.fetch_trending()

        assert len(repos) == 0
        assert repos == []

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_timeout_respected(self, mock_get):
        """Test that timeout is passed to request."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML_SINGLE_REPO
        mock_get.return_value = mock_response

        scraper = GitHubScraperService(timeout=30)
        scraper.fetch_trending()

        # Check that timeout was passed to get()
        call_kwargs = mock_get.call_args.kwargs
        assert call_kwargs['timeout'] == 30


class TestErrorHandling:
    """Test suite for error handling scenarios."""

    def setup_method(self):
        """Set up scraper instance for each test."""
        self.scraper = GitHubScraperService()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_network_error(self, mock_get):
        """Test handling of network errors."""
        mock_get.side_effect = requests.ConnectionError("Network error")

        with pytest.raises(requests.ConnectionError):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_timeout_error(self, mock_get):
        """Test handling of timeout errors."""
        mock_get.side_effect = requests.Timeout("Request timeout")

        with pytest.raises(requests.Timeout):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_http_404_error(self, mock_get):
        """Test handling of 404 HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_response.raise_for_status.side_effect = requests.HTTPError("404 Not Found")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_http_500_error(self, mock_get):
        """Test handling of 500 HTTP error."""
        mock_response = Mock()
        mock_response.status_code = 500
        mock_response.raise_for_status.side_effect = requests.HTTPError("500 Internal Server Error")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_http_403_error(self, mock_get):
        """Test handling of 403 Forbidden error."""
        mock_response = Mock()
        mock_response.status_code = 403
        mock_response.raise_for_status.side_effect = requests.HTTPError("403 Forbidden")
        mock_get.return_value = mock_response

        with pytest.raises(requests.HTTPError):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_generic_request_exception(self, mock_get):
        """Test handling of generic RequestException."""
        mock_get.side_effect = requests.RequestException("Generic error")

        with pytest.raises(requests.RequestException):
            self.scraper.fetch_trending()

    @patch('github_trending_mcp.services.github_scraper.requests.Session.get')
    def test_fetch_trending_malformed_html_graceful(self, mock_get):
        """Test that malformed HTML doesn't crash, returns empty list."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = MOCK_HTML_MALFORMED
        mock_get.return_value = mock_response

        # Should not raise exception, just return empty list
        repos = self.scraper.fetch_trending()
        assert len(repos) == 0


@pytest.mark.integration
class TestIntegration:
    """Integration tests that make real HTTP requests to GitHub."""

    def test_fetch_trending_live(self):
        """Integration test: Fetch real trending repos from GitHub.

        This test makes a real HTTP request to GitHub Trending.
        It may be slow and can fail if GitHub is down or rate limits.
        """
        scraper = GitHubScraperService(timeout=15)

        # Fetch trending repos
        repos = scraper.fetch_trending(since="daily")

        # Basic assertions
        assert isinstance(repos, list)

        # If repos were found, validate structure
        if len(repos) > 0:
            repo = repos[0]
            assert isinstance(repo, TrendingRepository)
            assert repo.name is not None
            assert repo.url is not None
            assert repo.url.startswith("https://github.com/")
            assert isinstance(repo.stars, int)
            assert isinstance(repo.forks, int)

            # Log the first repo for debugging
            print(f"\nFirst trending repo: {repo.name}")
            print(f"URL: {repo.url}")
            print(f"Language: {repo.language}")
            print(f"Stars: {repo.stars}")

    def test_fetch_trending_live_with_language(self):
        """Integration test: Fetch trending Python repos from GitHub.

        This test makes a real HTTP request with language filter.
        """
        scraper = GitHubScraperService(timeout=15)

        # Fetch trending Python repos
        repos = scraper.fetch_trending(language="python", since="weekly")

        # Basic assertions
        assert isinstance(repos, list)

        # Verify repos are TrendingRepository objects
        for repo in repos:
            assert isinstance(repo, TrendingRepository)
            # Language might be None for some repos, but URL should always exist
            assert repo.url.startswith("https://github.com/")
