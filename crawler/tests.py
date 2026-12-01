from unittest.mock import patch

from django.test import TestCase

from crawler.models import CrawlRun, SearchMatch
from crawler.services.crawl import run_crawl
from crawler.services.robots import is_allowed_to_crawl
from crawler.services.scraper import (
    extract_internal_links,
    find_search_term_matches,
    get_visible_text,
)


PAGE_A_URL = "https://example.com/"
PAGE_B_URL = "https://example.com/about/"
EXTERNAL_URL = "https://other-site.com/"

PAGE_A_HTML = f"""
<html>
<head><style>body {{ color: red; }}</style></head>
<body>
    <script>var ignoreMe = true;</script>
    <p>Welcome, hello world! We hope you enjoy your visit.</p>
    <a href="/about/">About us</a>
    <a href="{EXTERNAL_URL}">An external site</a>
</body>
</html>
"""

PAGE_B_HTML = """
<html>
<body>
    <p>This page does not mention the word we are looking for.</p>
</body>
</html>
"""


class GetVisibleTextTests(TestCase):
    def test_strips_scripts_and_styles(self):
        text = get_visible_text(PAGE_A_HTML)

        self.assertIn("Welcome, hello world!", text)
        self.assertNotIn("ignoreMe", text)
        self.assertNotIn("color: red", text)


class FindSearchTermMatchesTests(TestCase):
    def test_finds_a_case_insensitive_match_with_context(self):
        snippets = find_search_term_matches(PAGE_A_HTML, "HELLO")

        self.assertEqual(len(snippets), 1)
        self.assertIn("hello world", snippets[0].lower())

    def test_returns_empty_list_when_term_is_not_present(self):
        snippets = find_search_term_matches(PAGE_B_HTML, "hello")

        self.assertEqual(snippets, [])

    def test_returns_empty_list_for_a_blank_search_term(self):
        snippets = find_search_term_matches(PAGE_A_HTML, "   ")

        self.assertEqual(snippets, [])

    def test_stops_at_max_matches(self):
        html = "<html><body><p>" + "spam spam spam spam spam spam spam" + "</p></body></html>"

        snippets = find_search_term_matches(html, "spam", max_matches=3)

        self.assertEqual(len(snippets), 3)


class ExtractInternalLinksTests(TestCase):
    def test_keeps_only_links_on_the_same_domain(self):
        links = extract_internal_links(PAGE_A_HTML, PAGE_A_URL, PAGE_A_URL)

        self.assertIn(PAGE_B_URL, links)
        self.assertNotIn(EXTERNAL_URL, links)

    def test_resolves_relative_links_into_full_urls(self):
        links = extract_internal_links(PAGE_A_HTML, PAGE_A_URL, PAGE_A_URL)

        self.assertEqual(links, [PAGE_B_URL])


class RobotsPermissionTests(TestCase):
    @patch("crawler.services.robots.RobotFileParser.can_fetch")
    @patch("crawler.services.robots.RobotFileParser.read")
    def test_allows_crawling_when_robots_txt_says_yes(self, mock_read, mock_can_fetch):
        mock_can_fetch.return_value = True

        allowed = is_allowed_to_crawl("https://example.com/", "MyBot/1.0")

        self.assertTrue(allowed)


class RunCrawlTests(TestCase):
    @patch("crawler.services.crawl.is_allowed_to_crawl")
    @patch("crawler.services.crawl.download_page")
    def test_follows_internal_links_and_records_matches(
        self, mock_download_page, mock_is_allowed
    ):
        mock_is_allowed.return_value = True
        pages = {PAGE_A_URL: PAGE_A_HTML, PAGE_B_URL: PAGE_B_HTML}
        mock_download_page.side_effect = lambda url, user_agent: pages[url]

        crawl_run = run_crawl(PAGE_A_URL, "hello", max_pages=5)

        self.assertEqual(crawl_run.status, CrawlRun.STATUS_FINISHED)
        self.assertEqual(crawl_run.pages_visited, 2)
        self.assertEqual(crawl_run.matches_found, 1)

        self.assertEqual(SearchMatch.objects.count(), 1)
        match = SearchMatch.objects.first()
        self.assertEqual(match.url, PAGE_A_URL)

        requested_urls = [call.args[0] for call in mock_download_page.call_args_list]
        self.assertNotIn(EXTERNAL_URL, requested_urls)

    @patch("crawler.services.crawl.is_allowed_to_crawl")
    def test_stops_if_robots_txt_disallows_the_starting_page(self, mock_is_allowed):
        mock_is_allowed.return_value = False

        crawl_run = run_crawl(PAGE_A_URL, "hello", max_pages=5)

        self.assertEqual(crawl_run.pages_visited, 0)
        self.assertEqual(SearchMatch.objects.count(), 0)

    @patch("crawler.services.crawl.is_allowed_to_crawl")
    @patch("crawler.services.crawl.download_page")
    def test_respects_the_max_pages_limit(self, mock_download_page, mock_is_allowed):
        mock_is_allowed.return_value = True
        pages = {PAGE_A_URL: PAGE_A_HTML, PAGE_B_URL: PAGE_B_HTML}
        mock_download_page.side_effect = lambda url, user_agent: pages[url]

        crawl_run = run_crawl(PAGE_A_URL, "hello", max_pages=1)

        self.assertEqual(crawl_run.pages_visited, 1)
