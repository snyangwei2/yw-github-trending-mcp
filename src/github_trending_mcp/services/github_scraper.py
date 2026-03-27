"""GitHub Trending page scraper service."""

from typing import List, Optional
import requests
from bs4 import BeautifulSoup

from ..models.repository import TrendingRepository
from ..utils.logger import logger


BASE_URL = "https://github.com/trending"


class GitHubScraperService:
    """Service for scraping GitHub Trending pages."""

    def __init__(self, timeout: int = 10):
        """
        Initialize the GitHub scraper service.

        Args:
            timeout: Request timeout in seconds (default: 10)
        """
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'github-trending-mcp/1.0.0'
        })
        logger.info("GitHubScraperService initialized with timeout=%d", timeout)

    def fetch_trending(
        self,
        language: Optional[str] = None,
        since: str = "daily",
        spoken_language: Optional[str] = None
    ) -> List[TrendingRepository]:
        """
        Fetch trending repositories from GitHub.

        Args:
            language: Programming language filter (e.g., 'python', 'javascript')
            since: Time range - 'daily', 'weekly', or 'monthly' (default: 'daily')
            spoken_language: Spoken language filter (e.g., 'en', 'zh')

        Returns:
            List of TrendingRepository objects

        Raises:
            requests.RequestException: If the HTTP request fails
        """
        url = self._build_url(language, since, spoken_language)
        logger.info("Fetching trending repositories from: %s", url)

        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            logger.info("Successfully fetched HTML (status: %d)", response.status_code)

            repositories = self._parse_html(response.text)
            logger.info("Parsed %d repositories", len(repositories))
            return repositories

        except requests.RequestException as e:
            logger.error("Failed to fetch trending repositories: %s", str(e))
            raise

    def _build_url(
        self,
        language: Optional[str] = None,
        since: str = "daily",
        spoken_language: Optional[str] = None
    ) -> str:
        """
        Build GitHub Trending URL with query parameters.

        Args:
            language: Programming language filter
            since: Time range filter
            spoken_language: Spoken language filter

        Returns:
            Complete URL string
        """
        params = []

        if language:
            params.append(f"language={language}")
        if since:
            params.append(f"since={since}")
        if spoken_language:
            params.append(f"spoken_language_code={spoken_language}")

        if params:
            return f"{BASE_URL}?{'&'.join(params)}"
        return BASE_URL

    def _parse_html(self, html: str) -> List[TrendingRepository]:
        """
        Parse GitHub Trending HTML and extract repository data.

        Args:
            html: Raw HTML content from GitHub Trending page

        Returns:
            List of TrendingRepository objects
        """
        soup = BeautifulSoup(html, 'html.parser')
        repositories = []

        # Find all repository articles
        articles = soup.find_all('article', class_='Box-row')
        logger.debug("Found %d article elements", len(articles))

        for article in articles:
            try:
                repo = self._extract_repository(article)
                if repo:
                    repositories.append(repo)
            except Exception as e:
                logger.warning("Failed to extract repository from article: %s", str(e))
                continue

        return repositories

    def _extract_repository(self, article) -> Optional[TrendingRepository]:
        """
        Extract repository data from an article element.

        Args:
            article: BeautifulSoup article element

        Returns:
            TrendingRepository object or None if extraction fails
        """
        try:
            # Extract repository name and URL
            h2_elem = article.find('h2', class_='h3')
            if not h2_elem:
                logger.warning("No h2 element found in article")
                return None

            link = h2_elem.find('a')
            if not link:
                logger.warning("No link found in h2 element")
                return None

            # Get repo name and construct URL
            repo_path = link.get('href', '').strip('/')
            if not repo_path:
                logger.warning("Empty repository path")
                return None

            repo_name = repo_path  # e.g., "owner/repo"
            repo_url = f"https://github.com/{repo_path}"

            # Extract description
            description = None
            desc_elem = article.find('p', class_='col-9')
            if desc_elem:
                description = desc_elem.get_text(strip=True)

            # Extract programming language
            language = None
            lang_elem = article.find('span', attrs={'itemprop': 'programmingLanguage'})
            if lang_elem:
                language = lang_elem.get_text(strip=True)

            # Extract stars count
            stars = 0
            star_elem = article.find('svg', class_='octicon-star')
            if star_elem and star_elem.parent:
                star_text = star_elem.parent.get_text(strip=True)
                stars = self._parse_count(star_text)

            # Extract forks count
            forks = 0
            fork_elem = article.find('svg', class_='octicon-repo-forked')
            if fork_elem and fork_elem.parent:
                fork_text = fork_elem.parent.get_text(strip=True)
                forks = self._parse_count(fork_text)

            # Extract stars today (optional)
            stars_today = None
            stars_today_elem = article.find('span', class_='d-inline-block float-sm-right')
            if stars_today_elem:
                stars_today_text = stars_today_elem.get_text(strip=True)
                stars_today = self._parse_stars_today(stars_today_text)

            # Extract built_by contributors (optional)
            built_by = []
            built_by_section = article.find('span', string=lambda s: s and 'Built by' in s)
            if built_by_section:
                parent = built_by_section.find_parent()
                if parent:
                    avatars = parent.find_all('img', class_='avatar')
                    built_by = [
                        img.get('alt', '').strip('@')
                        for img in avatars
                        if img.get('alt')
                    ]

            return TrendingRepository(
                name=repo_name,
                url=repo_url,
                description=description,
                language=language,
                stars=stars,
                forks=forks,
                stars_today=stars_today,
                built_by=built_by
            )

        except Exception as e:
            logger.warning("Error extracting repository data: %s", str(e))
            return None

    def _parse_count(self, text: str) -> int:
        """
        Parse count values (stars/forks) from text.

        Handles formats like: '1,234', '1.2k', '10k'

        Args:
            text: Text containing the count

        Returns:
            Integer count value
        """
        if not text:
            return 0

        text = text.strip().replace(',', '')

        try:
            # Handle 'k' suffix (thousands)
            if 'k' in text.lower():
                num = float(text.lower().replace('k', ''))
                return int(num * 1000)
            # Handle 'm' suffix (millions)
            elif 'm' in text.lower():
                num = float(text.lower().replace('m', ''))
                return int(num * 1000000)
            else:
                return int(float(text))
        except (ValueError, TypeError):
            logger.debug("Failed to parse count from text: %s", text)
            return 0

    def _parse_stars_today(self, text: str) -> Optional[int]:
        """
        Parse stars today from text.

        Handles formats like: '123 stars today', '1,234 stars today'

        Args:
            text: Text containing stars today count

        Returns:
            Integer count or None if parsing fails
        """
        if not text:
            return None

        try:
            # Extract number from text like "123 stars today"
            import re
            match = re.search(r'([\d,]+)\s*stars?', text)
            if match:
                count_text = match.group(1).replace(',', '')
                return int(count_text)
        except (ValueError, TypeError, AttributeError):
            logger.debug("Failed to parse stars_today from text: %s", text)

        return None
