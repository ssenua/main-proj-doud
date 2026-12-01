<<<<<<< HEAD
<<<<<<< HEAD
# Django web crawler

A small Django project that crawls one website and tells you which pages mention a word or phrase. I built it to practice Django services, management commands and Docker, and to see how a polite crawler behaves.

You give it a starting URL and a search term. It follows links that stay on the same site, checks `robots.txt` before each page, waits a bit between requests, and saves every page where the term shows up along with a short snippet of the text around it.

## Running it

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
```

From the terminal:

```bash
python manage.py crawl_site --url https://quotes.toscrape.com/ --search-term love --max-pages 5
```

Or in the browser:

```bash
python manage.py runserver
```

Then open `http://127.0.0.1:8000/` for the search form. Past crawls are at `/history/`, and `/admin/` works once you've run `createsuperuser`.

One thing to know: the web form runs the whole crawl before the page loads, so a big crawl will just sit there. Keep `CRAWLER_MAX_PAGES` low for the browser and use the command for anything larger.

## Settings

These go in `.env`:

| Variable | Default | What it does |
|---|---|---|
| `CRAWLER_USER_AGENT` | `sitecrawler/1.0` | Sent with every request |
| `CRAWLER_DELAY_SECONDS` | `1.5` | Pause between pages |
| `CRAWLER_MAX_PAGES` | `10` | Most pages one crawl will visit |

Please only crawl sites you have permission to crawl.

## Docker

```bash
cp .env.example .env
docker compose up --build
```

It runs on port 8000 with gunicorn, applies migrations on startup, and keeps the SQLite file in a Docker volume. If you open it by IP or domain name, add that to `DJANGO_ALLOWED_HOSTS` in `.env`.

```bash
docker compose exec web python manage.py createsuperuser
docker compose exec web python manage.py crawl_site --url https://example.com/ --search-term hello
```

## Tests

```bash
python manage.py test
```

The tests don't touch the network. Requests are mocked.

## Where things are

- `crawler/services/crawl.py` – the crawl loop
- `crawler/services/scraper.py` – downloading pages, pulling out text and links
- `crawler/services/robots.py` – the robots.txt check
- `crawler/management/commands/crawl_site.py` – the command-line entry point
=======
# traveling-proj-doud
class project for doudkani back end final test.
>>>>>>> 225f4971447e873b9b089d2cc0e688826c2da816
=======
# traveling-proj-doud
class project for doudkani back end final test.
>>>>>>> 225f4971447e873b9b089d2cc0e688826c2da816
