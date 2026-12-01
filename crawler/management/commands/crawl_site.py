from django.core.management.base import BaseCommand, CommandError

from crawler.services.crawl import run_crawl


class Command(BaseCommand):
    help = "Crawl a site's internal pages and report which ones contain a word or phrase."

    def add_arguments(self, parser):
        parser.add_argument("--url", required=True)
        parser.add_argument("--search-term", required=True)
        parser.add_argument("--max-pages", type=int, default=None)

    def handle(self, *args, **options):
        url = options["url"]
        term = options["search_term"].strip()
        if not term:
            raise CommandError("--search-term cannot be empty.")

        self.stdout.write(f"Crawling {url} for '{term}'...")
        run = run_crawl(url, term, max_pages=options["max_pages"])

        self.stdout.write(
            self.style.SUCCESS(f"{run.pages_visited} page(s) visited, {run.matches_found} with a match.")
        )
