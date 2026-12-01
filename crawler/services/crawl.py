import time
from collections import deque

from django.conf import settings
from django.utils import timezone

from crawler.models import CrawlRun, SearchMatch
from crawler.services.robots import is_allowed_to_crawl
from crawler.services.scraper import (
    download_page,
    extract_internal_links,
    find_search_term_matches,
)


def run_crawl(start_url, search_term, max_pages=None):
    max_pages = max_pages or settings.CRAWLER_MAX_PAGES
    user_agent = settings.CRAWLER_USER_AGENT

    run = CrawlRun.objects.create(start_url=start_url, search_term=search_term)

    queue = deque([start_url])
    seen = {start_url}
    visited = 0
    matches = 0

    while queue and visited < max_pages:
        url = queue.popleft()

        if not is_allowed_to_crawl(url, user_agent):
            continue

        html = download_page(url, user_agent)
        if html is None:
            continue
        visited += 1

        snippets = find_search_term_matches(html, search_term)
        if snippets:
            SearchMatch.objects.create(
                crawl_run=run,
                url=url,
                search_term=search_term,
                match_count=len(snippets),
                snippet=snippets[0],
            )
            matches += 1

        for link in extract_internal_links(html, url, start_url):
            if link not in seen:
                seen.add(link)
                queue.append(link)

        if queue and visited < max_pages:
            time.sleep(settings.CRAWLER_DELAY_SECONDS)

    run.status = CrawlRun.STATUS_FINISHED
    run.pages_visited = visited
    run.matches_found = matches
    run.finished_at = timezone.now()
    run.save()
    return run
